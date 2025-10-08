#!/usr/bin/env python3
"""
Unit тести для логіки KnowledgeDesk Desktop Client
"""

import unittest
import sys
import os

# Додаємо поточну директорію до шляху для імпорту
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

class KnowledgeDeskLogic:
    """Клас з логікою без GUI для тестування"""
    
    def __init__(self):
        self.files = []
        self.filtered_files = []
        self.sort_ascending = True
        self.show_all_files = True
    
    def format_file_size(self, size_bytes):
        """Форматування розміру файлу"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
    
    def load_demo_files(self):
        """Завантаження демо файлів"""
        self.files = [
            {
                "id": 1,
                "name": "lecture_math.txt",
                "type": "txt",
                "size": 1024,
                "created": "2024-01-15 10:30:00",
                "modified": "2024-01-15 10:30:00",
                "uploaded_by": "student",
                "edited_by": "student"
            },
            {
                "id": 2,
                "name": "homework.py",
                "type": "py",
                "size": 2048,
                "created": "2024-01-16 14:20:00",
                "modified": "2024-01-16 16:45:00",
                "uploaded_by": "student",
                "edited_by": "student"
            },
            {
                "id": 3,
                "name": "diagram.jpg",
                "type": "jpg",
                "size": 51200,
                "created": "2024-01-17 09:15:00",
                "modified": "2024-01-17 09:15:00",
                "uploaded_by": "student",
                "edited_by": "student"
            },
            {
                "id": 4,
                "name": "notes.txt",
                "type": "txt",
                "size": 512,
                "created": "2024-01-18 11:00:00",
                "modified": "2024-01-18 11:00:00",
                "uploaded_by": "student",
                "edited_by": "student"
            }
        ]
        self.apply_filter("Всі файли")
    
    def apply_filter(self, filter_value):
        """Застосування фільтра"""
        if filter_value == "Всі файли":
            self.filtered_files = self.files.copy()
        elif filter_value == "Тільки .txt":
            self.filtered_files = [f for f in self.files if f["type"] == "txt"]
        elif filter_value == "Тільки .jpg":
            self.filtered_files = [f for f in self.files if f["type"] == "jpg"]
    
    def sort_by_column(self, column, ascending=True):
        """Сортування по колонці"""
        if column == "Назва":
            self.filtered_files.sort(key=lambda x: x["name"], reverse=not ascending)
        elif column == "Тип":
            self.filtered_files.sort(key=lambda x: x["type"], reverse=not ascending)
        elif column == "Розмір":
            self.filtered_files.sort(key=lambda x: x["size"], reverse=not ascending)
        elif column == "Дата створення":
            self.filtered_files.sort(key=lambda x: x["created"], reverse=not ascending)
        elif column == "Дата зміни":
            self.filtered_files.sort(key=lambda x: x["modified"], reverse=not ascending)
        elif column == "Завантажив":
            self.filtered_files.sort(key=lambda x: x["uploaded_by"], reverse=not ascending)
        elif column == "Редагував":
            self.filtered_files.sort(key=lambda x: x["edited_by"], reverse=not ascending)
    
    def delete_file(self, file_name):
        """Видалення файлу"""
        self.files = [f for f in self.files if f["name"] != file_name]
        self.apply_filter("Всі файли")
    
    def get_file_by_name(self, file_name):
        """Отримання файлу за назвою"""
        for file in self.files:
            if file["name"] == file_name:
                return file
        return None

class TestKnowledgeDeskLogic(unittest.TestCase):
    """Тести для логіки KnowledgeDesk"""
    
    def setUp(self):
        """Налаштування перед кожним тестом"""
        self.app = KnowledgeDeskLogic()
    
    def test_init(self):
        """Тест ініціалізації"""
        self.assertIsNotNone(self.app)
        self.assertEqual(len(self.app.files), 0)
        self.assertEqual(len(self.app.filtered_files), 0)
        self.assertTrue(self.app.sort_ascending)
        self.assertTrue(self.app.show_all_files)
    
    def test_format_file_size(self):
        """Тест форматування розміру файлу"""
        # Тест для байтів
        self.assertEqual(self.app.format_file_size(500), "500 B")
        
        # Тест для кілобайтів
        self.assertEqual(self.app.format_file_size(1536), "1.5 KB")
        
        # Тест для мегабайтів
        self.assertEqual(self.app.format_file_size(2097152), "2.0 MB")
    
    def test_load_demo_files(self):
        """Тест завантаження демо файлів"""
        self.app.load_demo_files()
        
        # Перевіряємо, що завантажилися демо файли
        self.assertEqual(len(self.app.files), 4)
        
        # Перевіряємо структуру першого файлу
        first_file = self.app.files[0]
        self.assertIn("id", first_file)
        self.assertIn("name", first_file)
        self.assertIn("type", first_file)
        self.assertIn("size", first_file)
        self.assertIn("created", first_file)
        self.assertIn("modified", first_file)
        self.assertIn("uploaded_by", first_file)
        self.assertIn("edited_by", first_file)
    
    def test_apply_filter_all_files(self):
        """Тест фільтрації - всі файли"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Встановлюємо фільтр "Всі файли"
        self.app.apply_filter("Всі файли")
        
        # Перевіряємо, що всі файли пройшли фільтр
        self.assertEqual(len(self.app.filtered_files), 4)
    
    def test_apply_filter_txt_files(self):
        """Тест фільтрації - тільки .txt файли"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Встановлюємо фільтр "Тільки .txt"
        self.app.apply_filter("Тільки .txt")
        
        # Перевіряємо, що тільки txt файли пройшли фільтр
        self.assertEqual(len(self.app.filtered_files), 2)
        for file in self.app.filtered_files:
            self.assertEqual(file["type"], "txt")
    
    def test_apply_filter_jpg_files(self):
        """Тест фільтрації - тільки .jpg файли"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Встановлюємо фільтр "Тільки .jpg"
        self.app.apply_filter("Тільки .jpg")
        
        # Перевіряємо, що тільки jpg файли пройшли фільтр
        self.assertEqual(len(self.app.filtered_files), 1)
        for file in self.app.filtered_files:
            self.assertEqual(file["type"], "jpg")
    
    def test_sort_by_name_ascending(self):
        """Тест сортування за назвою (зростання)"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Сортуємо за зростанням
        self.app.sort_by_column("Назва", ascending=True)
        
        # Перевіряємо, що файли відсортовані за зростанням
        names = [file["name"] for file in self.app.filtered_files]
        self.assertEqual(names, sorted(names))
    
    def test_sort_by_name_descending(self):
        """Тест сортування за назвою (спадання)"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Сортуємо за спаданням
        self.app.sort_by_column("Назва", ascending=False)
        
        # Перевіряємо, що файли відсортовані за спаданням
        names = [file["name"] for file in self.app.filtered_files]
        self.assertEqual(names, sorted(names, reverse=True))
    
    def test_sort_by_size(self):
        """Тест сортування за розміром"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Сортуємо за розміром
        self.app.sort_by_column("Розмір", ascending=True)
        
        # Перевіряємо, що файли відсортовані за розміром
        sizes = [file["size"] for file in self.app.filtered_files]
        self.assertEqual(sizes, sorted(sizes))
    
    def test_sort_by_type(self):
        """Тест сортування за типом"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Сортуємо за типом
        self.app.sort_by_column("Тип", ascending=True)
        
        # Перевіряємо, що файли відсортовані за типом
        types = [file["type"] for file in self.app.filtered_files]
        self.assertEqual(types, sorted(types))
    
    def test_delete_file(self):
        """Тест видалення файлу"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Видаляємо файл
        self.app.delete_file("lecture_math.txt")
        
        # Перевіряємо, що файл видалено
        self.assertEqual(len(self.app.files), 3)
        self.assertEqual(len(self.app.filtered_files), 3)
        
        # Перевіряємо, що файл не знайдено
        file = self.app.get_file_by_name("lecture_math.txt")
        self.assertIsNone(file)
    
    def test_get_file_by_name(self):
        """Тест отримання файлу за назвою"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Отримуємо файл
        file = self.app.get_file_by_name("homework.py")
        
        # Перевіряємо, що файл знайдено
        self.assertIsNotNone(file)
        self.assertEqual(file["name"], "homework.py")
        self.assertEqual(file["type"], "py")
    
    def test_get_nonexistent_file(self):
        """Тест отримання неіснуючого файлу"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Отримуємо неіснуючий файл
        file = self.app.get_file_by_name("nonexistent.txt")
        
        # Перевіряємо, що файл не знайдено
        self.assertIsNone(file)
    
    def test_individual_operation_sorting(self):
        """Тест індивідуальної операції - сортування за назвою (варіант 3)"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Тест сортування за зростанням
        self.app.sort_by_column("Назва", ascending=True)
        names_asc = [file["name"] for file in self.app.filtered_files]
        expected_asc = ["diagram.jpg", "homework.py", "lecture_math.txt", "notes.txt"]
        self.assertEqual(names_asc, expected_asc)
        
        # Тест сортування за спаданням
        self.app.sort_by_column("Назва", ascending=False)
        names_desc = [file["name"] for file in self.app.filtered_files]
        expected_desc = ["notes.txt", "lecture_math.txt", "homework.py", "diagram.jpg"]
        self.assertEqual(names_desc, expected_desc)
    
    def test_individual_operation_filtering(self):
        """Тест індивідуальної операції - фільтрація .txt, .jpg файлів (варіант 3)"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Тест фільтрації .txt файлів
        self.app.apply_filter("Тільки .txt")
        txt_files = [file["name"] for file in self.app.filtered_files]
        expected_txt = ["lecture_math.txt", "notes.txt"]
        self.assertEqual(sorted(txt_files), sorted(expected_txt))
        
        # Тест фільтрації .jpg файлів
        self.app.apply_filter("Тільки .jpg")
        jpg_files = [file["name"] for file in self.app.filtered_files]
        expected_jpg = ["diagram.jpg"]
        self.assertEqual(jpg_files, expected_jpg)
        
        # Тест фільтрації всіх файлів
        self.app.apply_filter("Всі файли")
        all_files = [file["name"] for file in self.app.filtered_files]
        expected_all = ["lecture_math.txt", "homework.py", "diagram.jpg", "notes.txt"]
        self.assertEqual(sorted(all_files), sorted(expected_all))

if __name__ == '__main__':
    # Запуск тестів
    unittest.main(verbosity=2)
