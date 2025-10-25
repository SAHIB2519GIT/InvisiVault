from flask import Flask, request, send_file, jsonify, render_template_string
from werkzeug.utils import secure_filename
import os
from crypto import encrypt_file, decrypt_file

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'output'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return send_file("index.html")

@app.route('/encrypt', methods=['POST'])
def encrypt_route():
    try:
        file = request.files['file']
        password = request.form['password']
        filename = secure_filename(file.filename)

        input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], f"encrypted_{filename}")

        file.save(input_path)
        encrypt_file(input_path, output_path, password)

        return send_file(output_path, as_attachment=True)
    except Exception as e:
        print("Encryption error:", e)
        return jsonify({"error": str(e)}), 500

@app.route('/decrypt', methods=['POST'])
def decrypt_route():
    try:
        file = request.files['file']
        password = request.form['password']
        filename = secure_filename(file.filename)

        input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], f"decrypted_{filename}")

        file.save(input_path)
        decrypt_file(input_path, output_path, password)

        return send_file(output_path, as_attachment=True)
    except ValueError as ve:
        print("Invalid password:", ve)
        return jsonify({"error": "Invalid password"}), 401
    except Exception as e:
        print("Decryption error:", e)
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
