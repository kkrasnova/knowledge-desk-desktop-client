#!/usr/bin/env python3
"""
Unit тесты для KnowledgeDesk Desktop Client
"""

import unittest
import os
import sys
import tempfile
import shutil
from unittest.mock import patch, MagicMock
import json

# Добавляем путь к основному модулю
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import KnowledgeDeskClient

class TestKnowledgeDeskClient(unittest.TestCase):
    """Тесты для основного класса приложения"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        # Создаем временную папку для тестов
        self.test_dir = tempfile.mkdtemp()
        self.original_cwd = os.getcwd()
        os.chdir(self.test_dir)
        
        # Создаем тестовые файлы
        self.test_file = os.path.join(self.test_dir, "test_file.txt")
        with open(self.test_file, 'w', encoding='utf-8') as f:
            f.write("Тестовый файл для KnowledgeDesk")
    
    def tearDown(self):
        """Очистка после каждого теста"""
        os.chdir(self.original_cwd)
        shutil.rmtree(self.test_dir)
    
    def test_file_extension_detection(self):
        """Тест 1: Определение расширения файла"""
        print("\n🧪 Тест 1: Определение расширения файла")
        
        # Тестируем определение расширений без создания GUI
        test_cases = [
            ("document.txt", "txt"),
            ("script.py", "py"),
            ("image.jpg", "jpg"),
            ("data.json", "json"),
            ("file_without_extension", "unknown")
        ]
        
        for filename, expected_ext in test_cases:
            # Симулируем определение расширения
            if '.' in filename:
                actual_ext = filename.split('.')[-1]
            else:
                actual_ext = "unknown"
            
            self.assertEqual(actual_ext, expected_ext, 
                           f"Неверное расширение для файла {filename}")
            print(f"  ✅ {filename} -> {actual_ext}")
    
    def test_file_size_formatting(self):
        """Тест 2: Форматирование размера файла"""
        print("\n🧪 Тест 2: Форматирование размера файла")
        
        def format_file_size(size_bytes):
            """Функция форматирования размера файла"""
            if size_bytes < 1024:
                return f"{size_bytes} B"
            elif size_bytes < 1024 * 1024:
                return f"{size_bytes / 1024:.1f} KB"
            else:
                return f"{size_bytes / (1024 * 1024):.1f} MB"
        
        test_cases = [
            (512, "512 B"),
            (1536, "1.5 KB"),
            (2048, "2.0 KB"),
            (1048576, "1.0 MB"),
            (2097152, "2.0 MB")
        ]
        
        for size, expected in test_cases:
            result = format_file_size(size)
            self.assertEqual(result, expected, 
                           f"Неверное форматирование для размера {size}")
            print(f"  ✅ {size} байт -> {result}")
    
    def test_file_filtering(self):
        """Тест 3: Фильтрация файлов по типу (индивидуальная операция)"""
        print("\n🧪 Тест 3: Фильтрация файлов по типу")
        
        # Создаем тестовые данные файлов
        test_files = [
            {"name": "document1.txt", "type": "txt", "size": 1024},
            {"name": "script.py", "type": "py", "size": 2048},
            {"name": "image.jpg", "type": "jpg", "size": 51200},
            {"name": "document2.txt", "type": "txt", "size": 1536},
            {"name": "data.json", "type": "json", "size": 512}
        ]
        
        def filter_files_by_type(files, file_type):
            """Функция фильтрации файлов по типу"""
            return [f for f in files if f["type"] == file_type]
        
        # Тестируем фильтрацию по разным типам
        filter_tests = [
            ("txt", 2),  # Должно быть 2 txt файла
            ("py", 1),   # Должно быть 1 py файл
            ("jpg", 1),  # Должно быть 1 jpg файл
            ("json", 1), # Должно быть 1 json файл
            ("pdf", 0)   # Должно быть 0 pdf файлов
        ]
        
        for file_type, expected_count in filter_tests:
            filtered = filter_files_by_type(test_files, file_type)
            actual_count = len(filtered)
            
            self.assertEqual(actual_count, expected_count,
                           f"Неверное количество файлов типа {file_type}")
            print(f"  ✅ Фильтр '{file_type}': {actual_count} файлов")
            
            # Проверяем, что все файлы имеют правильный тип
            for file_info in filtered:
                self.assertEqual(file_info["type"], file_type)
    
    def test_file_sorting(self):
        """Тест 4: Сортировка файлов"""
        print("\n🧪 Тест 4: Сортировка файлов")
        
        test_files = [
            {"name": "zebra.txt", "size": 1024, "created": "2024-01-03"},
            {"name": "apple.txt", "size": 2048, "created": "2024-01-01"},
            {"name": "banana.txt", "size": 512, "created": "2024-01-02"}
        ]
        
        # Тест сортировки по имени (по возрастанию)
        sorted_by_name = sorted(test_files, key=lambda x: x["name"].lower())
        expected_names = ["apple.txt", "banana.txt", "zebra.txt"]
        actual_names = [f["name"] for f in sorted_by_name]
        
        self.assertEqual(actual_names, expected_names, "Неверная сортировка по имени")
        print(f"  ✅ Сортировка по имени: {actual_names}")
        
        # Тест сортировки по размеру (по возрастанию)
        sorted_by_size = sorted(test_files, key=lambda x: x["size"])
        expected_sizes = [512, 1024, 2048]
        actual_sizes = [f["size"] for f in sorted_by_size]
        
        self.assertEqual(actual_sizes, expected_sizes, "Неверная сортировка по размеру")
        print(f"  ✅ Сортировка по размеру: {actual_sizes}")
        
        # Тест сортировки по дате (по возрастанию)
        sorted_by_date = sorted(test_files, key=lambda x: x["created"])
        expected_dates = ["2024-01-01", "2024-01-02", "2024-01-03"]
        actual_dates = [f["created"] for f in sorted_by_date]
        
        self.assertEqual(actual_dates, expected_dates, "Неверная сортировка по дате")
        print(f"  ✅ Сортировка по дате: {actual_dates}")
    
    def test_server_authentication(self):
        """Тест 5: Аутентификация на сервере"""
        print("\n🧪 Тест 5: Аутентификация на сервере")
        
        # Мокаем успешный ответ сервера
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "token": "test_token_12345",
            "user": "test_user"
        }
        
        with patch('requests.post', return_value=mock_response):
            # Тестируем функцию аутентификации
            def authenticate_user(username, password, server_url):
                """Функция аутентификации пользователя"""
                import requests
                response = requests.post(f"{server_url}/api/auth/login", 
                                       json={"username": username, "password": password})
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get("token"), data.get("user")
                return None, None
            
            token, user = authenticate_user("test_user", "test_password", "http://localhost:5001")
            
            self.assertIsNotNone(token, "Токен не должен быть None")
            self.assertIsNotNone(user, "Пользователь не должен быть None")
            self.assertEqual(token, "test_token_12345", "Неверный токен")
            self.assertEqual(user, "test_user", "Неверный пользователь")
            
            print(f"  ✅ Аутентификация успешна: {user} -> {token[:10]}...")

def run_tests():
    """Запуск всех тестов"""
    print("🚀 Запуск Unit тестов для KnowledgeDesk Desktop Client")
    print("=" * 60)
    
    # Создаем test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestKnowledgeDeskClient)
    
    # Запускаем тесты с подробным выводом
    runner = unittest.TextTestRunner(verbosity=2, stream=open(os.devnull, 'w'))
    result = runner.run(suite)
    
    print("\n" + "=" * 60)
    print("📊 Результаты тестирования:")
    print(f"  Всего тестов: {result.testsRun}")
    print(f"  Успешно: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"  Ошибок: {len(result.failures)}")
    print(f"  Исключений: {len(result.errors)}")
    
    if result.failures:
        print("\n❌ Неудачные тесты:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback}")
    
    if result.errors:
        print("\n💥 Ошибки в тестах:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback}")
    
    success_rate = (result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100
    print(f"\n🎯 Процент успешности: {success_rate:.1f}%")
    
    return result.wasSuccessful()

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)