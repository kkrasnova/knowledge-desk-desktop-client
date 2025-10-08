#!/usr/bin/env python3
"""
Фінальний тест всієї функціональності KnowledgeDesk
"""

import subprocess
import sys
import time
import os

def run_command(command, description):
    """Запуск команди з описом"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print(f"✅ {description} - успішно")
            return True
        else:
            print(f"❌ {description} - помилка")
            print(f"   Вивід: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print(f"⏰ {description} - таймаут")
        return False
    except Exception as e:
        print(f"❌ {description} - виняток: {e}")
        return False

def main():
    """Головна функція тестування"""
    print("=" * 60)
    print("🧪 ФІНАЛЬНИЙ ТЕСТ KNOWLEDGEDESK")
    print("=" * 60)
    
    # Перевіряємо, що ми в правильній директорії
    if not os.path.exists("main.py"):
        print("❌ Файл main.py не знайдено. Переконайтеся, що ви в правильній директорії.")
        return
    
    tests_passed = 0
    total_tests = 0
    
    # Тест 1: Перевірка залежностей
    total_tests += 1
    if run_command("python3 -c 'import requests, tkinter, PIL'", "Перевірка залежностей"):
        tests_passed += 1
    
    # Тест 2: Unit тести логіки
    total_tests += 1
    if run_command("python3 test_logic.py", "Unit тести логіки"):
        tests_passed += 1
    
    # Тест 3: Запуск сервера
    total_tests += 1
    print(f"\n🔄 Запуск сервера...")
    server_process = subprocess.Popen(["python3", "simple_server.py"], 
                                    stdout=subprocess.PIPE, 
                                    stderr=subprocess.PIPE)
    time.sleep(3)  # Чекаємо запуску сервера
    
    # Перевіряємо, чи сервер запущений
    try:
        import requests
        response = requests.get('http://localhost:5001/api/health', timeout=5)
        if response.status_code == 200:
            print("✅ Сервер запущений успішно")
            tests_passed += 1
        else:
            print("❌ Сервер не відповідає")
    except:
        print("❌ Сервер не запущений")
    
    # Тест 4: Тест інтеграції
    total_tests += 1
    if run_command("python3 test_integration.py", "Тест інтеграції з сервером"):
        tests_passed += 1
    
    # Тест 5: Перевірка файлів проекту
    total_tests += 1
    required_files = [
        "main.py", "main_simple.py", "simple_server.py",
        "test_logic.py", "test_knowledge_desk.py", "test_integration.py",
        "requirements.txt", "server_requirements.txt",
        "README.md", "ІНСТРУКЦІЇ.md"
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if not missing_files:
        print("✅ Всі необхідні файли присутні")
        tests_passed += 1
    else:
        print(f"❌ Відсутні файли: {', '.join(missing_files)}")
    
    # Зупиняємо сервер
    try:
        server_process.terminate()
        server_process.wait(timeout=5)
    except:
        server_process.kill()
    
    # Підсумок
    print("\n" + "=" * 60)
    print("📊 РЕЗУЛЬТАТИ ТЕСТУВАННЯ")
    print("=" * 60)
    print(f"✅ Пройдено тестів: {tests_passed}/{total_tests}")
    print(f"📈 Відсоток успіху: {(tests_passed/total_tests)*100:.1f}%")
    
    if tests_passed == total_tests:
        print("\n🎉 ВСІ ТЕСТИ ПРОЙШЛИ УСПІШНО!")
        print("\n📋 ІНСТРУКЦІЇ ДЛЯ ЗАПУСКУ:")
        print("1. Запустіть сервер: python3 simple_server.py")
        print("2. У новому терміналі запустіть клієнт: python3 main.py")
        print("3. Або для спрощеної версії: python3 main_simple.py")
        print("\n🔑 Дані для входу:")
        print("   Сервер: http://localhost:5001")
        print("   Логін: student")
        print("   Пароль: password")
        print("   Або використовуйте 'Демо режим'")
    else:
        print(f"\n⚠️  {total_tests - tests_passed} тестів не пройшли")
        print("Перевірте помилки вище та виправте їх")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
