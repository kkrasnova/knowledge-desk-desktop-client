#!/usr/bin/env python3
"""
KnowledgeDesk - Desktop Client (Simplified Version)
Система для роботи з віддаленою папкою з файлами
Варіант 3: .py, .jpg файли, сортування за назвою, фільтр .txt, .jpg
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests
import json
import os
import threading
from datetime import datetime

class KnowledgeDeskClient:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("KnowledgeDesk - Desktop Client")
        self.root.geometry("1200x800")
        
        # API налаштування
        self.api_base = "http://localhost:5001/api"  # За замовчуванням
        self.auth_token = None
        self.current_user = None
        
        # Дані файлів
        self.files = []
        self.filtered_files = []
        self.sort_ascending = True
        self.show_all_files = True
        
        # Локальна папка для синхронізації
        self.sync_folder = None
        
        self.setup_ui()
        self.show_login_dialog()
    
    def setup_ui(self):
        """Налаштування інтерфейсу"""
        # Головне меню
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Меню файлів
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Завантажити файл", command=self.upload_file)
        file_menu.add_command(label="Синхронізація", command=self.sync_files)
        file_menu.add_separator()
        file_menu.add_command(label="Вихід", command=self.root.quit)
        
        # Меню налаштувань
        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Налаштування", menu=settings_menu)
        settings_menu.add_command(label="Налаштувати сервер", command=self.configure_server)
        settings_menu.add_command(label="Вибрати папку синхронізації", command=self.select_sync_folder)
        
        # Головний фрейм
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Панель інструментів
        toolbar = ttk.Frame(main_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        # Кнопки
        ttk.Button(toolbar, text="Оновити", command=self.refresh_files).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Завантажити", command=self.upload_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Вивантажити", command=self.download_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Вивантажити всі", command=self.download_all_files).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Видалити", command=self.delete_file).pack(side=tk.LEFT, padx=(0, 5))
        
        # Розділювач
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # Фільтри та сортування
        ttk.Label(toolbar, text="Фільтр:").pack(side=tk.LEFT, padx=(0, 5))
        self.filter_var = tk.StringVar(value="Всі файли")
        filter_combo = ttk.Combobox(toolbar, textvariable=self.filter_var, 
                                   values=["Всі файли", "Тільки .txt", "Тільки .jpg"], 
                                   state="readonly", width=15)
        filter_combo.pack(side=tk.LEFT, padx=(0, 10))
        filter_combo.bind("<<ComboboxSelected>>", self.apply_filter)
        
        ttk.Label(toolbar, text="Сортування:").pack(side=tk.LEFT, padx=(0, 5))
        self.sort_var = tk.StringVar(value="Назва ↑")
        sort_combo = ttk.Combobox(toolbar, textvariable=self.sort_var,
                                 values=["Назва ↑", "Назва ↓"], 
                                 state="readonly", width=12)
        sort_combo.pack(side=tk.LEFT, padx=(0, 10))
        sort_combo.bind("<<ComboboxSelected>>", self.apply_sort)
        
        # Таблиця файлів
        self.setup_file_table(main_frame)
        
        # Панель перегляду
        self.setup_preview_panel(main_frame)
        
        # Статус бар
        self.status_var = tk.StringVar(value="Готово")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(fill=tk.X, pady=(10, 0))
    
    def setup_file_table(self, parent):
        """Налаштування таблиці файлів"""
        # Фрейм для таблиці
        table_frame = ttk.Frame(parent)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # Створення Treeview
        columns = ("Назва", "Тип", "Розмір", "Дата створення", "Дата зміни", "Завантажив", "Редагував")
        self.file_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Налаштування колонок
        for col in columns:
            self.file_tree.heading(col, text=col, command=lambda c=col: self.sort_by_column(c))
            self.file_tree.column(col, width=120, minwidth=80)
        
        # Скроллбари
        v_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.file_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.file_tree.xview)
        self.file_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Розміщення
        self.file_tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Події
        self.file_tree.bind("<Double-1>", self.on_file_double_click)
        self.file_tree.bind("<Button-1>", self.on_file_select)
    
    def setup_preview_panel(self, parent):
        """Налаштування панелі перегляду"""
        preview_frame = ttk.LabelFrame(parent, text="Перегляд файлу", height=200)
        preview_frame.pack(fill=tk.X, pady=(10, 0))
        preview_frame.pack_propagate(False)
        
        # Текстовий перегляд
        self.preview_text = tk.Text(preview_frame, height=8, wrap=tk.WORD)
        self.preview_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Перегляд зображень (спрощений)
        self.preview_image = ttk.Label(preview_frame, text="Перегляд зображень недоступний\n(встановіть Pillow для повної функціональності)")
        self.preview_image.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def show_login_dialog(self):
        """Діалог авторизації"""
        login_window = tk.Toplevel(self.root)
        login_window.title("Авторизація")
        login_window.geometry("400x300")
        login_window.resizable(False, False)
        login_window.transient(self.root)
        login_window.grab_set()
        
        # Центрування
        login_window.geometry("+%d+%d" % (self.root.winfo_rootx() + 50, self.root.winfo_rooty() + 50))
        
        # Форма авторизації
        ttk.Label(login_window, text="KnowledgeDesk", font=("Arial", 16, "bold")).pack(pady=20)
        
        # Сервер
        server_frame = ttk.Frame(login_window)
        server_frame.pack(fill=tk.X, padx=20, pady=10)
        ttk.Label(server_frame, text="Сервер:").pack(anchor=tk.W)
        self.server_var = tk.StringVar(value="http://localhost:5001")
        ttk.Entry(server_frame, textvariable=self.server_var).pack(fill=tk.X, pady=(5, 0))
        
        # Логін
        login_frame = ttk.Frame(login_window)
        login_frame.pack(fill=tk.X, padx=20, pady=10)
        ttk.Label(login_frame, text="Логін:").pack(anchor=tk.W)
        self.username_var = tk.StringVar(value="student")
        ttk.Entry(login_frame, textvariable=self.username_var).pack(fill=tk.X, pady=(5, 0))
        
        # Пароль
        password_frame = ttk.Frame(login_window)
        password_frame.pack(fill=tk.X, padx=20, pady=10)
        ttk.Label(password_frame, text="Пароль:").pack(anchor=tk.W)
        self.password_var = tk.StringVar(value="password")
        ttk.Entry(password_frame, textvariable=self.password_var, show="*").pack(fill=tk.X, pady=(5, 0))
        
        # Кнопки
        button_frame = ttk.Frame(login_window)
        button_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Демо режим (слева)
        demo_btn = ttk.Button(button_frame, text="Демо режим", command=lambda: self.demo_mode(login_window))
        demo_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Кнопки справа
        cancel_btn = ttk.Button(button_frame, text="Скасувати", command=login_window.destroy)
        cancel_btn.pack(side=tk.RIGHT)
        
        login_btn = ttk.Button(button_frame, text="Увійти", command=lambda: self.login(login_window))
        login_btn.pack(side=tk.RIGHT, padx=(0, 5))
        
        # Принудительное обновление окна
        login_window.update_idletasks()
        login_window.update()
    
    def login(self, login_window):
        """Авторизація користувача"""
        server = self.server_var.get()
        username = self.username_var.get()
        password = self.password_var.get()
        
        if not server or not username or not password:
            messagebox.showerror("Помилка", "Заповніть всі поля")
            return
        
        self.api_base = f"{server}/api"
        
        try:
            # Спроба авторизації
            response = requests.post(f"{self.api_base}/auth/login", 
                                   json={"username": username, "password": password},
                                   timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                self.auth_token = data.get("token")
                self.current_user = username
                login_window.destroy()
                self.refresh_files()
                self.status_var.set(f"Увійшли як: {username}")
            else:
                messagebox.showerror("Помилка авторизації", "Невірний логін або пароль")
                
        except requests.exceptions.RequestException:
            messagebox.showerror("Помилка", "Не вдалося підключитися до сервера")
    
    def demo_mode(self, login_window):
        """Демо режим без сервера"""
        self.auth_token = "demo_token"
        self.current_user = "demo_user"
        login_window.destroy()
        self.load_demo_files()
        self.status_var.set("Демо режим")
    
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
        self.apply_filter()
    
    def refresh_files(self):
        """Оновлення списку файлів"""
        if not self.auth_token:
            return
        
        if self.auth_token == "demo_token":
            self.load_demo_files()
            return
        
        try:
            headers = {"Authorization": f"Bearer {self.auth_token}"}
            response = requests.get(f"{self.api_base}/files", headers=headers, timeout=10)
            
            if response.status_code == 200:
                self.files = response.json()
                self.apply_filter()
                self.status_var.set("Файли оновлено")
            else:
                messagebox.showerror("Помилка", "Не вдалося завантажити файли")
                
        except requests.exceptions.RequestException:
            messagebox.showerror("Помилка", "Помилка підключення до сервера")
    
    def apply_filter(self, event=None):
        """Застосування фільтра"""
        filter_value = self.filter_var.get()
        
        if filter_value == "Всі файли":
            self.filtered_files = self.files.copy()
        elif filter_value == "Тільки .txt":
            self.filtered_files = [f for f in self.files if f["type"] == "txt"]
        elif filter_value == "Тільки .jpg":
            self.filtered_files = [f for f in self.files if f["type"] == "jpg"]
        
        self.apply_sort()
    
    def apply_sort(self, event=None):
        """Застосування сортування"""
        sort_value = self.sort_var.get()
        
        if sort_value == "Назва ↑":
            self.sort_ascending = True
        elif sort_value == "Назва ↓":
            self.sort_ascending = False
        
        self.sort_by_column("Назва")
    
    def sort_by_column(self, column):
        """Сортування по колонці"""
        if column == "Назва":
            self.filtered_files.sort(key=lambda x: x["name"], reverse=not self.sort_ascending)
        elif column == "Тип":
            self.filtered_files.sort(key=lambda x: x["type"], reverse=not self.sort_ascending)
        elif column == "Розмір":
            self.filtered_files.sort(key=lambda x: x["size"], reverse=not self.sort_ascending)
        elif column == "Дата створення":
            self.filtered_files.sort(key=lambda x: x["created"], reverse=not self.sort_ascending)
        elif column == "Дата зміни":
            self.filtered_files.sort(key=lambda x: x["modified"], reverse=not self.sort_ascending)
        elif column == "Завантажив":
            self.filtered_files.sort(key=lambda x: x["uploaded_by"], reverse=not self.sort_ascending)
        elif column == "Редагував":
            self.filtered_files.sort(key=lambda x: x["edited_by"], reverse=not self.sort_ascending)
        
        self.update_file_table()
    
    def update_file_table(self):
        """Оновлення таблиці файлів"""
        # Очищення таблиці
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
        
        # Додавання файлів
        for file in self.filtered_files:
            size_str = self.format_file_size(file["size"])
            self.file_tree.insert("", "end", values=(
                file["name"],
                file["type"],
                size_str,
                file["created"],
                file["modified"],
                file["uploaded_by"],
                file["edited_by"]
            ))
    
    def format_file_size(self, size_bytes):
        """Форматування розміру файлу"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
    
    def on_file_select(self, event):
        """Обробка вибору файлу"""
        selection = self.file_tree.selection()
        if selection:
            item = self.file_tree.item(selection[0])
            values = item["values"]
            if values:
                file_name = values[0]
                file_type = values[1]
                self.preview_file(file_name, file_type)
    
    def on_file_double_click(self, event):
        """Обробка подвійного кліку по файлу"""
        selection = self.file_tree.selection()
        if selection:
            item = self.file_tree.item(selection[0])
            values = item["values"]
            if values:
                file_name = values[0]
                file_type = values[1]
                self.preview_file(file_name, file_type)
    
    def preview_file(self, file_name, file_type):
        """Перегляд файлу"""
        # Очищення панелі перегляду
        self.preview_text.delete(1.0, tk.END)
        self.preview_image.config(text="")
        
        if file_type in ["py", "txt"]:
            # Текстовий перегляд
            self.preview_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            self.preview_image.pack_forget()
            
            # Демо контент
            if file_type == "py":
                content = f"# {file_name}\nprint('Hello, World!')\n\n# Демо Python код\nfor i in range(5):\n    print(f'Ітерація {i}')"
            else:
                content = f"Це демо текстовий файл: {file_name}\n\nТут може бути контент лекції або нотаток."
            
            self.preview_text.insert(1.0, content)
            
        elif file_type == "jpg":
            # Перегляд зображення (спрощений)
            self.preview_text.pack_forget()
            self.preview_image.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            self.preview_image.config(text=f"Зображення: {file_name}\n\nДля перегляду зображень встановіть Pillow:\npip install Pillow")
    
    def upload_file(self):
        """Завантаження файлу"""
        file_path = filedialog.askopenfilename(
            title="Виберіть файл для завантаження",
            filetypes=[("Всі файли", "*.*"), ("Python файли", "*.py"), ("Зображення", "*.jpg"), ("Текстові файли", "*.txt")]
        )
        
        if not file_path:
            return
        
        if self.auth_token == "demo_token":
            messagebox.showinfo("Демо режим", "У демо режимі завантаження недоступне")
            return
        
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.post(f"{self.api_base}/files/upload", 
                                       files=files, headers=headers, timeout=30)
            
            if response.status_code == 200:
                messagebox.showinfo("Успіх", "Файл завантажено")
                self.refresh_files()
            else:
                messagebox.showerror("Помилка", "Не вдалося завантажити файл")
                
        except requests.exceptions.RequestException:
            messagebox.showerror("Помилка", "Помилка підключення до сервера")
    
    def download_file(self):
        """Вивантаження файлу"""
        selection = self.file_tree.selection()
        if not selection:
            messagebox.showwarning("Попередження", "Виберіть файл для вивантаження")
            return
        
        item = self.file_tree.item(selection[0])
        values = item["values"]
        if not values:
            return
        
        file_name = values[0]
        file_type = values[1]
        
        # Определяем правильное расширение файла
        if '.' not in file_name:
            if file_type == "txt":
                file_name = f"{file_name}.txt"
            elif file_type == "py":
                file_name = f"{file_name}.py"
            elif file_type == "jpg":
                file_name = f"{file_name}.jpg"
        
        if self.auth_token == "demo_token":
            # Демо режим - создаем реальные файлы для демонстрации
            self.download_demo_file(file_name, file_type)
            return
        
        # Определяем типы файлов для диалога сохранения
        filetypes = []
        if file_type == "txt":
            filetypes = [("Текстові файли", "*.txt"), ("Всі файли", "*.*")]
        elif file_type == "py":
            filetypes = [("Python файли", "*.py"), ("Всі файли", "*.*")]
        elif file_type == "jpg":
            filetypes = [("Зображення", "*.jpg"), ("Всі файли", "*.*")]
        else:
            filetypes = [("Всі файли", "*.*")]
        
        save_path = filedialog.asksaveasfilename(
            title="Зберегти файл як",
            initialvalue=file_name,
            filetypes=filetypes,
            defaultextension=f".{file_type}"
        )
        
        if not save_path:
            return
        
        try:
            headers = {"Authorization": f"Bearer {self.auth_token}"}
            response = requests.get(f"{self.api_base}/files/download/{file_name}", 
                                  headers=headers, timeout=30)
            
            if response.status_code == 200:
                with open(save_path, 'wb') as f:
                    f.write(response.content)
                messagebox.showinfo("Успіх", f"Файл збережено: {save_path}")
            else:
                messagebox.showerror("Помилка", "Не вдалося вивантажити файл")
                
        except requests.exceptions.RequestException:
            messagebox.showerror("Помилка", "Помилка підключення до сервера")
    
    def download_demo_file(self, file_name, file_type):
        """Создание и сохранение демо файла"""
        # Определяем типы файлов для диалога сохранения
        filetypes = []
        if file_type == "txt":
            filetypes = [("Текстові файли", "*.txt"), ("Всі файли", "*.*")]
        elif file_type == "py":
            filetypes = [("Python файли", "*.py"), ("Всі файли", "*.*")]
        elif file_type == "jpg":
            filetypes = [("Зображення", "*.jpg"), ("Всі файли", "*.*")]
        else:
            filetypes = [("Всі файли", "*.*")]
        
        save_path = filedialog.asksaveasfilename(
            title="Зберегти демо файл як",
            initialvalue=file_name,
            filetypes=filetypes,
            defaultextension=f".{file_type}"
        )
        
        if not save_path:
            return
        
        try:
            # Создаем содержимое файла в зависимости от типа
            if file_type == "txt":
                content = f"""Це демо текстовий файл: {file_name}

Тут може бути контент лекції або нотаток.

Приклад вмісту:
- Математичні формули
- Конспекти лекцій
- Домашні завдання
- Нотатки

Дата створення: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Створено в KnowledgeDesk Demo Mode
"""
                with open(save_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                    
            elif file_type == "py":
                content = f"""#!/usr/bin/env python3
# -*- coding: utf-8 -*-
\"\"\"
Демо Python файл: {file_name}
Створено в KnowledgeDesk Demo Mode
\"\"\"

def main():
    print("Привіт з KnowledgeDesk!")
    print(f"Файл: {file_name}")
    print(f"Дата створення: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}")
    
    # Приклад коду
    numbers = [1, 2, 3, 4, 5]
    squares = [x**2 for x in numbers]
    
    print("\\nКвадрати чисел:")
    for num, square in zip(numbers, squares):
        print(f"{num}² = {square}")

if __name__ == "__main__":
    main()
"""
                with open(save_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                    
            elif file_type == "jpg":
                # Создаем простое изображение для демо
                try:
                    from PIL import Image, ImageDraw, ImageFont
                    
                    # Создаем изображение 400x300
                    img = Image.new('RGB', (400, 300), color='lightblue')
                    draw = ImageDraw.Draw(img)
                    
                    # Добавляем текст
                    try:
                        # Пытаемся использовать системный шрифт
                        font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 20)
                    except:
                        try:
                            font = ImageFont.truetype("arial.ttf", 20)
                        except:
                            font = ImageFont.load_default()
                    
                    text = f"Demo Image\\n{file_name}\\nKnowledgeDesk"
                    draw.text((50, 100), text, fill='darkblue', font=font)
                    
                    # Добавляем простую фигуру
                    draw.rectangle([50, 200, 350, 250], outline='red', width=3)
                    draw.text((60, 210), "Demo Rectangle", fill='red', font=font)
                    
                    img.save(save_path, 'JPEG')
                    
                except ImportError:
                    # Если Pillow не установлен, создаем текстовый файл с описанием
                    content = f"""Демо зображення: {file_name}

Це демо файл зображення, створений в KnowledgeDesk.

Для створення реальних зображень встановіть Pillow:
pip install Pillow

Дата створення: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
                    # Сохраняем как текстовый файл с расширением .txt
                    save_path_txt = save_path.replace('.jpg', '_description.txt')
                    with open(save_path_txt, 'w', encoding='utf-8') as f:
                        f.write(content)
                    save_path = save_path_txt
            
            messagebox.showinfo("Успіх", f"Демо файл збережено: {save_path}")
            
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося створити демо файл: {str(e)}")
    
    def download_all_files(self):
        """Массовая выгрузка всех файлов"""
        if not self.filtered_files:
            messagebox.showwarning("Попередження", "Немає файлів для вивантаження")
            return
        
        # Выбираем папку для сохранения
        save_folder = filedialog.askdirectory(
            title="Виберіть папку для збереження всіх файлів"
        )
        
        if not save_folder:
            return
        
        if self.auth_token == "demo_token":
            # Демо режим - создаем все файлы
            self.download_all_demo_files(save_folder)
            return
        
        # Режим с сервером
        success_count = 0
        error_count = 0
        
        for file_info in self.filtered_files:
            file_name = file_info["name"]
            file_type = file_info["type"]
            
            # Определяем правильное расширение файла
            if '.' not in file_name:
                if file_type == "txt":
                    file_name = f"{file_name}.txt"
                elif file_type == "py":
                    file_name = f"{file_name}.py"
                elif file_type == "jpg":
                    file_name = f"{file_name}.jpg"
            
            save_path = os.path.join(save_folder, file_name)
            
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.get(f"{self.api_base}/files/download/{file_name}", 
                                      headers=headers, timeout=30)
                
                if response.status_code == 200:
                    with open(save_path, 'wb') as f:
                        f.write(response.content)
                    success_count += 1
                else:
                    error_count += 1
                    
            except requests.exceptions.RequestException:
                error_count += 1
        
        # Показываем результат
        if error_count == 0:
            messagebox.showinfo("Успіх", f"Всі файли збережено в папку: {save_folder}\\nЗбережено файлів: {success_count}")
        else:
            messagebox.showwarning("Частково успішно", 
                                 f"Збережено файлів: {success_count}\\nПомилок: {error_count}\\nПапка: {save_folder}")
    
    def download_all_demo_files(self, save_folder):
        """Создание всех демо файлов в выбранной папке"""
        success_count = 0
        error_count = 0
        
        for file_info in self.filtered_files:
            file_name = file_info["name"]
            file_type = file_info["type"]
            
            # Определяем правильное расширение файла
            if '.' not in file_name:
                if file_type == "txt":
                    file_name = f"{file_name}.txt"
                elif file_type == "py":
                    file_name = f"{file_name}.py"
                elif file_type == "jpg":
                    file_name = f"{file_name}.jpg"
            
            save_path = os.path.join(save_folder, file_name)
            
            try:
                # Создаем содержимое файла в зависимости от типа
                if file_type == "txt":
                    content = f"""Це демо текстовий файл: {file_name}

Тут може бути контент лекції або нотаток.

Приклад вмісту:
- Математичні формули
- Конспекти лекцій
- Домашні завдання
- Нотатки

Дата створення: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Створено в KnowledgeDesk Demo Mode
"""
                    with open(save_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                        
                elif file_type == "py":
                    content = f"""#!/usr/bin/env python3
# -*- coding: utf-8 -*-
\"\"\"
Демо Python файл: {file_name}
Створено в KnowledgeDesk Demo Mode
\"\"\"

def main():
    print("Привіт з KnowledgeDesk!")
    print(f"Файл: {file_name}")
    print(f"Дата створення: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}")
    
    # Приклад коду
    numbers = [1, 2, 3, 4, 5]
    squares = [x**2 for x in numbers]
    
    print("\\nКвадрати чисел:")
    for num, square in zip(numbers, squares):
        print(f"{num}² = {square}")

if __name__ == "__main__":
    main()
"""
                    with open(save_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                        
                elif file_type == "jpg":
                    # Создаем простое изображение для демо
                    try:
                        from PIL import Image, ImageDraw, ImageFont
                        
                        # Создаем изображение 400x300
                        img = Image.new('RGB', (400, 300), color='lightblue')
                        draw = ImageDraw.Draw(img)
                        
                        # Добавляем текст
                        try:
                            # Пытаемся использовать системный шрифт
                            font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 20)
                        except:
                            try:
                                font = ImageFont.truetype("arial.ttf", 20)
                            except:
                                font = ImageFont.load_default()
                        
                        text = f"Demo Image\\n{file_name}\\nKnowledgeDesk"
                        draw.text((50, 100), text, fill='darkblue', font=font)
                        
                        # Добавляем простую фигуру
                        draw.rectangle([50, 200, 350, 250], outline='red', width=3)
                        draw.text((60, 210), "Demo Rectangle", fill='red', font=font)
                        
                        img.save(save_path, 'JPEG')
                        
                    except ImportError:
                        # Если Pillow не установлен, создаем текстовый файл с описанием
                        content = f"""Демо зображення: {file_name}

Це демо файл зображення, створений в KnowledgeDesk.

Для створення реальних зображень встановіть Pillow:
pip install Pillow

Дата створення: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
                        # Сохраняем как текстовый файл с расширением .txt
                        save_path_txt = save_path.replace('.jpg', '_description.txt')
                        with open(save_path_txt, 'w', encoding='utf-8') as f:
                            f.write(content)
                        save_path = save_path_txt
                
                success_count += 1
                
            except Exception as e:
                error_count += 1
                print(f"Помилка при створенні файлу {file_name}: {str(e)}")
        
        # Показываем результат
        if error_count == 0:
            messagebox.showinfo("Успіх", f"Всі демо файли створено в папку: {save_folder}\\nСтворено файлів: {success_count}")
        else:
            messagebox.showwarning("Частково успішно", 
                                 f"Створено файлів: {success_count}\\nПомилок: {error_count}\\nПапка: {save_folder}")
    
    def delete_file(self):
        """Видалення файлу"""
        selection = self.file_tree.selection()
        if not selection:
            messagebox.showwarning("Попередження", "Виберіть файл для видалення")
            return
        
        item = self.file_tree.item(selection[0])
        values = item["values"]
        if not values:
            return
        
        file_name = values[0]
        
        if messagebox.askyesno("Підтвердження", f"Видалити файл '{file_name}'?"):
            if self.auth_token == "demo_token":
                # Демо видалення
                self.files = [f for f in self.files if f["name"] != file_name]
                self.apply_filter()
                messagebox.showinfo("Успіх", "Файл видалено")
                return
            
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.delete(f"{self.api_base}/files/{file_name}", 
                                         headers=headers, timeout=10)
                
                if response.status_code == 200:
                    messagebox.showinfo("Успіх", "Файл видалено")
                    self.refresh_files()
                else:
                    messagebox.showerror("Помилка", "Не вдалося видалити файл")
                    
            except requests.exceptions.RequestException:
                messagebox.showerror("Помилка", "Помилка підключення до сервера")
    
    def sync_files(self):
        """Синхронізація файлів"""
        if not self.sync_folder:
            messagebox.showwarning("Попередження", "Спочатку виберіть папку для синхронізації")
            return
        
        if self.auth_token == "demo_token":
            messagebox.showinfo("Демо режим", "У демо режимі синхронізація недоступна")
            return
        
        messagebox.showinfo("Синхронізація", "Функція синхронізації буде реалізована в наступній версії")
    
    def select_sync_folder(self):
        """Вибір папки для синхронізації"""
        folder = filedialog.askdirectory(title="Виберіть папку для синхронізації")
        if folder:
            self.sync_folder = folder
            self.status_var.set(f"Папка синхронізації: {folder}")
    
    def configure_server(self):
        """Налаштування сервера"""
        messagebox.showinfo("Налаштування", "Для зміни сервера перезапустіть програму")
    
    def run(self):
        """Запуск додатку"""
        self.root.mainloop()

if __name__ == "__main__":
    app = KnowledgeDeskClient()
    app.run()
