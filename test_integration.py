#!/usr/bin/env python3
"""
Тест інтеграції клієнта з сервером
"""

import requests
import time
import json

def test_server_connection():
    """Тест підключення до сервера"""
    print("Тестування підключення до сервера...")
    
    # Чекаємо, поки сервер запуститься
    time.sleep(2)
    
    try:
        # Тест health check
        response = requests.get('http://localhost:5001/api/health', timeout=5)
        print(f"Health check: {response.status_code}")
        if response.status_code == 200:
            print("✅ Сервер працює")
            return True
        else:
            print(f"❌ Сервер повернув статус {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Помилка підключення: {e}")
        return False

def test_authentication():
    """Тест авторизації"""
    print("\nТестування авторизації...")
    
    try:
        # Тест успішної авторизації
        response = requests.post('http://localhost:5001/api/auth/login', 
                               json={'username': 'student', 'password': 'password'},
                               timeout=5)
        print(f"Авторизація: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Авторизація успішна")
            print(f"Токен: {data.get('token', 'N/A')[:20]}...")
            return data.get('token')
        else:
            print(f"❌ Авторизація невдала: {response.status_code}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Помилка авторизації: {e}")
        return None

def test_files_api(token):
    """Тест API файлів"""
    print("\nТестування API файлів...")
    
    if not token:
        print("❌ Немає токена для тестування")
        return False
    
    try:
        headers = {'Authorization': f'Bearer {token}'}
        response = requests.get('http://localhost:5001/api/files', 
                              headers=headers, timeout=5)
        print(f"Отримання файлів: {response.status_code}")
        
        if response.status_code == 200:
            files = response.json()
            print(f"✅ Отримано {len(files)} файлів")
            for file in files[:3]:  # Показуємо перші 3 файли
                print(f"  - {file['name']} ({file['type']})")
            return True
        else:
            print(f"❌ Помилка отримання файлів: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Помилка API файлів: {e}")
        return False

def main():
    """Головна функція тестування"""
    print("=== Тест інтеграції KnowledgeDesk ===\n")
    
    # Тест 1: Підключення до сервера
    if not test_server_connection():
        print("\n❌ Сервер недоступний. Переконайтеся, що сервер запущений:")
        print("   python3 simple_server.py")
        return
    
    # Тест 2: Авторизація
    token = test_authentication()
    if not token:
        print("\n❌ Авторизація невдала")
        return
    
    # Тест 3: API файлів
    if not test_files_api(token):
        print("\n❌ API файлів не працює")
        return
    
    print("\n✅ Всі тести пройшли успішно!")
    print("\nТепер можна запустити клієнт:")
    print("   python3 main.py")
    print("   або")
    print("   python3 main_simple.py")

if __name__ == "__main__":
    main()
