#!/usr/bin/env python3
"""
Простий сервер для тестування KnowledgeDesk Desktop Client
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import uuid
from datetime import datetime
import json

app = Flask(__name__)
CORS(app, origins=['*'], methods=['GET', 'POST', 'DELETE'], allow_headers=['Content-Type', 'Authorization'])

# Простий "база даних" в пам'яті
users = {
    "student": "password",
    "admin": "admin123"
}

# Файл для сохранения информации о файлах
files_db_path = "files_database.json"
upload_folder = "uploads"

# Створюємо папку для завантажених файлів
if not os.path.exists(upload_folder):
    os.makedirs(upload_folder)

# Загружаем базу данных файлов при запуске
def load_files_db():
    """Загрузка базы данных файлов из JSON файла"""
    if os.path.exists(files_db_path):
        try:
            with open(files_db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

# Сохраняем базу данных файлов
def save_files_db(files_db):
    """Сохранение базы данных файлов в JSON файл"""
    with open(files_db_path, 'w', encoding='utf-8') as f:
        json.dump(files_db, f, ensure_ascii=False, indent=2)

# Загружаем существующую базу данных при запуске
files_db = load_files_db()

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Авторизація користувача"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if username in users and users[username] == password:
        token = str(uuid.uuid4())
        return jsonify({"token": token, "user": username})
    else:
        return jsonify({"error": "Invalid credentials"}), 401

@app.route('/api/files', methods=['GET'])
def get_files():
    """Отримання списку файлів"""
    # Синхронизируем базу данных с реальными файлами
    sync_files_with_folder()
    
    # Возвращаем файлы из базы данных
    return jsonify(files_db)

def sync_files_with_folder():
    """Синхронизация базы данных с папкой uploads"""
    global files_db
    
    # Получаем список файлов в папке
    actual_files = set()
    if os.path.exists(upload_folder):
        actual_files = set(os.listdir(upload_folder))
    
    # Удаляем из базы файлы, которых нет в папке
    files_db = [f for f in files_db if f['name'] in actual_files]
    
    # Добавляем новые файлы из папки, которых нет в базе
    existing_names = {f['name'] for f in files_db}
    
    for filename in actual_files:
        if filename not in existing_names:
            file_path = os.path.join(upload_folder, filename)
            if os.path.isfile(file_path):
                file_stat = os.stat(file_path)
                file_ext = filename.split('.')[-1] if '.' in filename else 'unknown'
                
                files_db.append({
                    "id": len(files_db) + 1,
                    "name": filename,
                    "type": file_ext,
                    "size": file_stat.st_size,
                    "created": datetime.fromtimestamp(file_stat.st_ctime).strftime("%Y-%m-%d %H:%M:%S"),
                    "modified": datetime.fromtimestamp(file_stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                    "uploaded_by": "student",
                    "edited_by": "student"
                })
    
    # Сохраняем обновленную базу
    save_files_db(files_db)

@app.route('/api/files/upload', methods=['POST'])
def upload_file():
    """Завантаження файлу"""
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    # Зберігаємо файл
    filename = file.filename
    file_path = os.path.join(upload_folder, filename)
    file.save(file_path)
    
    # Додаємо до бази даних
    file_info = {
        "id": len(files_db) + 10,
        "name": filename,
        "type": filename.split('.')[-1] if '.' in filename else 'unknown',
        "size": os.path.getsize(file_path),
        "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "modified": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "uploaded_by": "student",
        "edited_by": "student"
    }
    
    files_db.append(file_info)
    # Сохраняем базу данных после добавления файла
    save_files_db(files_db)
    
    return jsonify({"message": "File uploaded successfully", "file": file_info})

@app.route('/api/files/download/<filename>', methods=['GET'])
def download_file(filename):
    """Вивантаження файлу"""
    file_path = os.path.join(upload_folder, filename)
    
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        return jsonify({"error": "File not found"}), 404

@app.route('/api/files/<filename>', methods=['DELETE'])
def delete_file(filename):
    """Видалення файлу"""
    file_path = os.path.join(upload_folder, filename)
    
    if os.path.exists(file_path):
        os.remove(file_path)
        
        # Видаляємо з бази даних
        global files_db
        files_db = [f for f in files_db if f['name'] != filename]
        # Сохраняем базу данных после удаления файла
        save_files_db(files_db)
        
        return jsonify({"message": "File deleted successfully"})
    else:
        return jsonify({"error": "File not found"}), 404

@app.route('/api/health', methods=['GET'])
def health_check():
    """Перевірка стану сервера"""
    return jsonify({"status": "ok", "message": "KnowledgeDesk Server is running"})

if __name__ == '__main__':
    print("Запуск KnowledgeDesk Server...")
    print("Сервер буде доступний за адресою: http://localhost:5001")
    print("Для зупинки натисніть Ctrl+C")
    
    app.run(debug=True, host='0.0.0.0', port=5001)
