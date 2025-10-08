#!/usr/bin/env python3
"""
Unit тести для KnowledgeDesk Desktop Client (Simplified Version)
"""

import unittest
import tkinter as tk
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Додаємо поточну директорію до шляху для імпорту
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main_simple import KnowledgeDeskClient

class TestKnowledgeDeskClient(unittest.TestCase):
    """Тести для основного класу KnowledgeDeskClient"""
    
    def setUp(self):
        """Налаштування перед кожним тестом"""
        # Створюємо мок для tkinter
        with patch('tkinter.Tk'):
            self.app = KnowledgeDeskClient()
            self.app.root = Mock()
    
    def test_init(self):
        """Тест ініціалізації клієнта"""
        self.assertIsNotNone(self.app)
        self.assertIsNone(self.app.auth_token)
        self.assertIsNone(self.app.current_user)
        self.assertEqual(self.app.api_base, "http://localhost:5000/api")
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
        self.app.filter_var.set("Всі файли")
        self.app.apply_filter()
        
        # Перевіряємо, що всі файли пройшли фільтр
        self.assertEqual(len(self.app.filtered_files), 4)
    
    def test_apply_filter_txt_files(self):
        """Тест фільтрації - тільки .txt файли"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Встановлюємо фільтр "Тільки .txt"
        self.app.filter_var.set("Тільки .txt")
        self.app.apply_filter()
        
        # Перевіряємо, що тільки txt файли пройшли фільтр
        self.assertEqual(len(self.app.filtered_files), 2)
        for file in self.app.filtered_files:
            self.assertEqual(file["type"], "txt")
    
    def test_apply_filter_jpg_files(self):
        """Тест фільтрації - тільки .jpg файли"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        
        # Встановлюємо фільтр "Тільки .jpg"
        self.app.filter_var.set("Тільки .jpg")
        self.app.apply_filter()
        
        # Перевіряємо, що тільки jpg файли пройшли фільтр
        self.assertEqual(len(self.app.filtered_files), 1)
        for file in self.app.filtered_files:
            self.assertEqual(file["type"], "jpg")
    
    def test_sort_by_name_ascending(self):
        """Тест сортування за назвою (зростання)"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        self.app.apply_filter()
        
        # Встановлюємо сортування за зростанням
        self.app.sort_ascending = True
        self.app.sort_by_column("Назва")
        
        # Перевіряємо, що файли відсортовані за зростанням
        names = [file["name"] for file in self.app.filtered_files]
        self.assertEqual(names, sorted(names))
    
    def test_sort_by_name_descending(self):
        """Тест сортування за назвою (спадання)"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        self.app.apply_filter()
        
        # Встановлюємо сортування за спаданням
        self.app.sort_ascending = False
        self.app.sort_by_column("Назва")
        
        # Перевіряємо, що файли відсортовані за спаданням
        names = [file["name"] for file in self.app.filtered_files]
        self.assertEqual(names, sorted(names, reverse=True))
    
    def test_sort_by_size(self):
        """Тест сортування за розміром"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        self.app.apply_filter()
        
        # Сортуємо за розміром
        self.app.sort_by_column("Розмір")
        
        # Перевіряємо, що файли відсортовані за розміром
        sizes = [file["size"] for file in self.app.filtered_files]
        self.assertEqual(sizes, sorted(sizes))
    
    def test_sort_by_type(self):
        """Тест сортування за типом"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        self.app.apply_filter()
        
        # Сортуємо за типом
        self.app.sort_by_column("Тип")
        
        # Перевіряємо, що файли відсортовані за типом
        types = [file["type"] for file in self.app.filtered_files]
        self.assertEqual(types, sorted(types))
    
    def test_demo_mode_login(self):
        """Тест демо режиму авторизації"""
        # Мокаємо login_window
        mock_login_window = Mock()
        
        # Викликаємо демо режим
        self.app.demo_mode(mock_login_window)
        
        # Перевіряємо, що встановлені демо дані
        self.assertEqual(self.app.auth_token, "demo_token")
        self.assertEqual(self.app.current_user, "demo_user")
        
        # Перевіряємо, що завантажилися демо файли
        self.assertEqual(len(self.app.files), 4)
    
    @patch('requests.post')
    def test_successful_login(self, mock_post):
        """Тест успішної авторизації"""
        # Налаштовуємо мок відповіді
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"token": "test_token"}
        mock_post.return_value = mock_response
        
        # Мокаємо login_window
        mock_login_window = Mock()
        
        # Встановлюємо тестові дані
        self.app.server_var.set("http://testserver:5000")
        self.app.username_var.set("testuser")
        self.app.password_var.set("testpass")
        
        # Викликаємо авторизацію
        self.app.login(mock_login_window)
        
        # Перевіряємо результат
        self.assertEqual(self.app.auth_token, "test_token")
        self.assertEqual(self.app.current_user, "testuser")
        self.assertEqual(self.app.api_base, "http://testserver:5000/api")
    
    @patch('requests.post')
    def test_failed_login(self, mock_post):
        """Тест невдалої авторизації"""
        # Налаштовуємо мок відповіді з помилкою
        mock_response = Mock()
        mock_response.status_code = 401
        mock_post.return_value = mock_response
        
        # Мокаємо login_window
        mock_login_window = Mock()
        
        # Встановлюємо тестові дані
        self.app.server_var.set("http://testserver:5000")
        self.app.username_var.set("wronguser")
        self.app.password_var.set("wrongpass")
        
        # Викликаємо авторизацію
        self.app.login(mock_login_window)
        
        # Перевіряємо, що токен не встановлений
        self.assertIsNone(self.app.auth_token)
        self.assertIsNone(self.app.current_user)
    
    def test_preview_python_file(self):
        """Тест перегляду Python файлу"""
        # Мокаємо елементи інтерфейсу
        self.app.preview_text = Mock()
        self.app.preview_image = Mock()
        
        # Викликаємо перегляд Python файлу
        self.app.preview_file("test.py", "py")
        
        # Перевіряємо, що текстовий перегляд активний
        self.app.preview_text.pack.assert_called()
        self.app.preview_image.pack_forget.assert_called()
        self.app.preview_text.insert.assert_called()
    
    def test_preview_text_file(self):
        """Тест перегляду текстового файлу"""
        # Мокаємо елементи інтерфейсу
        self.app.preview_text = Mock()
        self.app.preview_image = Mock()
        
        # Викликаємо перегляд текстового файлу
        self.app.preview_file("test.txt", "txt")
        
        # Перевіряємо, що текстовий перегляд активний
        self.app.preview_text.pack.assert_called()
        self.app.preview_image.pack_forget.assert_called()
        self.app.preview_text.insert.assert_called()
    
    def test_preview_image_file(self):
        """Тест перегляду зображення"""
        # Мокаємо елементи інтерфейсу
        self.app.preview_text = Mock()
        self.app.preview_image = Mock()
        
        # Викликаємо перегляд зображення
        self.app.preview_file("test.jpg", "jpg")
        
        # Перевіряємо, що перегляд зображення активний
        self.app.preview_text.pack_forget.assert_called()
        self.app.preview_image.pack.assert_called()
        self.app.preview_image.config.assert_called()

class TestFileOperations(unittest.TestCase):
    """Тести для операцій з файлами"""
    
    def setUp(self):
        """Налаштування перед кожним тестом"""
        with patch('tkinter.Tk'):
            self.app = KnowledgeDeskClient()
            self.app.root = Mock()
            self.app.auth_token = "demo_token"
    
    def test_demo_upload_file(self):
        """Тест завантаження файлу в демо режимі"""
        # Мокаємо messagebox
        with patch('tkinter.messagebox.showinfo') as mock_showinfo:
            self.app.upload_file()
            mock_showinfo.assert_called_with("Демо режим", "У демо режимі завантаження недоступне")
    
    def test_demo_download_file(self):
        """Тест вивантаження файлу в демо режимі"""
        # Мокаємо messagebox
        with patch('tkinter.messagebox.showinfo') as mock_showinfo:
            self.app.download_file()
            mock_showinfo.assert_called_with("Демо режим", "У демо режимі вивантаження недоступне")
    
    def test_demo_delete_file(self):
        """Тест видалення файлу в демо режимі"""
        # Завантажуємо демо файли
        self.app.load_demo_files()
        self.app.apply_filter()
        
        # Мокаємо messagebox
        with patch('tkinter.messagebox.askyesno', return_value=True):
            with patch('tkinter.messagebox.showinfo') as mock_showinfo:
                # Мокаємо вибір файлу
                self.app.file_tree = Mock()
                self.app.file_tree.selection.return_value = ["item1"]
                self.app.file_tree.item.return_value = {"values": ["test.txt", "txt", "1024", "2024-01-01", "2024-01-01", "user", "user"]}
                
                self.app.delete_file()
                
                # Перевіряємо, що файл видалено
                self.assertEqual(len(self.app.files), 3)
                mock_showinfo.assert_called_with("Успіх", "Файл видалено")

if __name__ == '__main__':
    # Запуск тестів
    unittest.main(verbosity=2)
