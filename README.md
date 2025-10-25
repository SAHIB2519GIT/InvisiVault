🛡️ InvisiVault

InvisiVault is a secure web application built using the MERN stack (MongoDB, Express, React, Node.js) that allows users to encrypt, store, and hide sensitive files with an extra layer of cybersecurity.

It combines steganography (hiding data within images) and file encryption to create a personal digital vault that protects confidential files even if access is compromised.

🚀 Features

✅ User Authentication – Secure login and signup using JWT and bcrypt
✅ File Encryption – Files are encrypted using AES or custom crypto algorithms before saving
✅ Steganography Integration – Hide sensitive data within images for stealth storage
✅ File Upload & Download – Easily upload, encrypt, and retrieve secured files
✅ Decryption & Restoration – Decrypt and restore original files when needed
✅ Responsive Frontend – Modern UI built with React + TailwindCSS
✅ API Integration – Backend powered by Express and MongoDB
✅ Error Handling & Security Measures – Environment variables, route protection, and validation checks

🧠 Tech Stack

Frontend: React.js, Tailwind CSS
Backend: Node.js, Express.js
Database: MongoDB
Security: Crypto module (AES Encryption), JWT, bcrypt, dotenv
Other Tools: Multer (file upload), fs module, path, mongoose

⚙️ Installation & Setup

Follow these steps to run the project locally 👇

1️⃣ Clone the repository
git clone https://github.com/SAHIB2519GIT/InvisiVault.git
cd InvisiVault

2️⃣ Install dependencies for backend and frontend
cd backend
npm install
cd ../frontend
npm install

3️⃣ Create a .env file in the backend folder

Example:

PORT=5000
MONGO_URI=your_mongodb_connection_string
JWT_SECRET=your_secret_key

4️⃣ Run the backend server
cd backend
npm start

5️⃣ Run the frontend

Open another terminal:

cd frontend
npm start

6️⃣ Visit the app

Go to:
👉 http://localhost:3000

🧰 Folder Structure
InvisiVault/
│
├── backend/
│   ├── controllers/
│   ├── models/
│   ├── routes/
│   ├── uploads/           # Temporary encrypted files
│   ├── output/            # Decrypted or processed files
│   ├── server.js
│   └── .env
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── ...
│
├── .gitignore
├── README.md
└── package.json

🔒 Security Highlights

Uses AES encryption for file safety.

Files are stored in encrypted format.

Optional steganography mode for advanced concealment.

JWT authentication ensures only authorized access.

No sensitive keys hardcoded — all stored in .env.

💡 Future Enhancements

Add 2FA authentication for stronger security

Implement cloud-based encrypted storage (AWS S3 or Firebase)

Add user activity logs for admin tracking

Enable sharing encrypted files via secure links

🧑‍💻 Author

Sahibjot Singh
🎓 BCA Student | 🛡️ Cybersecurity Enthusiast | 💻 MERN Developer
📍 Yamunanagar, Haryana
📫 sahibxvivo@gmail.com

⭐ Show Your Support

If you found this project interesting or learned something new,
don’t forget to star the repo 🌟 and connect with me on LinkedIn!
