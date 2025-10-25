from crypto import encrypt_file, decrypt_file

# Create sample file
with open("sample.txt", "w") as f:
    f.write("This is a secret message!")

# Encrypt
encrypt_file("sample.txt", "sample.enc", "correctpassword")
print("✅ Encrypted successfully!")

# Try decrypting with wrong password
try:
    decrypt_file("sample.enc", "wrong.txt", "wrongpassword")
    print("⚠️ Decrypted with wrong password — still broken!")
except Exception as e:
    print("❌ Correct behavior:", e)

# Try decrypting with correct password
try:
    decrypt_file("sample.enc", "right.txt", "correctpassword")
    print("✅ Decrypted successfully with correct password!")
except Exception as e:
    print("❌ Error:", e)
