from crypto import encrypt_file, decrypt_file

# Test encryption and decryption
encrypt_file("backend/sample.txt", "MyStrongPassword")
decrypt_file("backend/encrypted_files/sample.txt.enc", "MyStrongPassword")
