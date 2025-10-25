import os
import sqlite3
import argparse
import hashlib
import uuid
import datetime
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

DB_PATH = "files.db"
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ---------- crypto helpers (same as before) ----------
def derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=200000,
        backend=default_backend()
    )
    return kdf.derive(password.encode())

def encrypt_bytes(data: bytes, password: str):
    salt = os.urandom(16)
    key = derive_key(password, salt)
    nonce = os.urandom(12)
    aesgcm = AESGCM(key)
    ct = aesgcm.encrypt(nonce, data, None)
    return salt, nonce, ct

def decrypt_bytes(salt: bytes, nonce: bytes, ct: bytes, password: str):
    key = derive_key(password, salt)
    aesgcm = AESGCM(key)
    return aesgcm.decrypt(nonce, ct, None)

# ---------- DB helper (simple) ----------
def ensure_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        stored_name TEXT,
        salt BLOB,
        nonce BLOB,
        hash TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    conn.close()

def insert_metadata(filename, stored_name, salt, nonce, sha256_hex):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO files (filename, stored_name, salt, nonce, hash)
    VALUES (?, ?, ?, ?, ?)
    """, (filename, stored_name, salt, nonce, sha256_hex))
    conn.commit()
    conn.close()

def fetch_metadata_by_stored_name(stored_name):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT filename, stored_name, salt, nonce, hash, timestamp FROM files WHERE stored_name = ?", (stored_name,))
    row = cur.fetchone()
    conn.close()
    return row

def list_files():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, filename, stored_name, hash, timestamp FROM files ORDER BY timestamp DESC")
    rows = cur.fetchall()
    conn.close()
    return rows

# ---------- file operations ----------
def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def encrypt_file(path, password):
    with open(path, "rb") as f:
        data = f.read()
    salt, nonce, ct = encrypt_bytes(data, password)
    stored_name = f"{uuid.uuid4().hex}.enc"
    out_path = os.path.join(UPLOAD_DIR, stored_name)
    # store: salt || nonce || ciphertext
    with open(out_path, "wb") as out:
        out.write(salt)
        out.write(nonce)
        out.write(ct)
    sha_hex = file_sha256(path)
    insert_metadata(os.path.basename(path), stored_name, salt, nonce, sha_hex)
    return stored_name, out_path

def decrypt_file(stored_name, password, out_path=None):
    meta = fetch_metadata_by_stored_name(stored_name)
    if not meta:
        raise FileNotFoundError("No metadata found for stored file: " + stored_name)
    _, _, salt, nonce, stored_hash, timestamp = meta
    enc_path = os.path.join(UPLOAD_DIR, stored_name)
    if not os.path.exists(enc_path):
        raise FileNotFoundError("Encrypted file not found at: " + enc_path)
    with open(enc_path, "rb") as f:
        s = f.read(16)
        n = f.read(12)
        ct = f.read()
    # sanity: check salt/nonce match DB (they should)
    if s != salt or n != nonce:
        raise ValueError("Metadata mismatch (salt/nonce) — possible tampering.")
    try:
        plaintext = decrypt_bytes(salt, nonce, ct, password)
    except Exception as e:
        raise ValueError("Decryption failed (wrong password or data tampered).") from e
    if out_path is None:
        # default to original filename prefixed with 'decrypted_'
        original_name = meta[0]
        out_path = os.path.join(".", f"decrypted_{original_name}")
    with open(out_path, "wb") as out:
        out.write(plaintext)
    # verify SHA matches if we want (optional)
    sha = hashlib.sha256(plaintext).hexdigest()
    if sha != stored_hash:
        print("Warning: SHA256 mismatch! File may have been tampered.")
    return out_path

# ---------- CLI ----------
def main():
    ensure_db()
    p = argparse.ArgumentParser(description="InvisiVault file encrypt/decrypt tool")
    sub = p.add_subparsers(dest="cmd")

    enc = sub.add_parser("encrypt", help="Encrypt a file")
    enc.add_argument("path", help="Path to input file")
    enc.add_argument("password", help="Password to derive key")

    dec = sub.add_parser("decrypt", help="Decrypt a stored file")
    dec.add_argument("stored_name", help="Stored .enc filename (in uploads/)")
    dec.add_argument("password", help="Password used to encrypt")
    dec.add_argument("--out", help="Output path (optional)")

    lst = sub.add_parser("list", help="List stored files")

    args = p.parse_args()
    if args.cmd == "encrypt":
        stored_name, out = encrypt_file(args.path, args.password)
        print(f"Encrypted -> stored as: {stored_name}  (path: {out})")
    elif args.cmd == "decrypt":
        out = decrypt_file(args.stored_name, args.password, args.out)
        print(f"Decrypted -> written to: {out}")
    elif args.cmd == "list":
        rows = list_files()
        if not rows:
            print("No files stored yet.")
            return
        for r in rows:
            print(f"id:{r[0]}  orig:{r[1]}  stored:{r[2]}  sha256:{r[3]}  ts:{r[4]}")
    else:
        p.print_help()

if __name__ == "__main__":
    main();
