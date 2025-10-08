#!/usr/bin/env python3
"""
KnowledgeDesk - Desktop Client (Fixed Version)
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
        
        # Індикатор режиму роботи
        self.mode_var = tk.StringVar(value="")
        mode_bar = ttk.Label(main_frame, textvariable=self.mode_var, relief=tk.SUNKEN, foreground="blue")
        mode_bar.pack(fill=tk.X, pady=(0, 10))
    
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
        login_window.geometry("450x350")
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
        
        # Кнопки - используем обычные tk.Button вместо ttk.Button
        button_frame = tk.Frame(login_window)
        button_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Демо режим (слева)
        demo_btn = tk.Button(button_frame, text="Демо режим", command=lambda: self.demo_mode(login_window),
                           bg="lightblue", font=("Arial", 10, "bold"))
        demo_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Кнопки справа
        cancel_btn = tk.Button(button_frame, text="Скасувати", command=login_window.destroy,
                             bg="lightcoral", font=("Arial", 10))
        cancel_btn.pack(side=tk.RIGHT)
        
        login_btn = tk.Button(button_frame, text="Увійти", command=lambda: self.login(login_window),
                            bg="lightgreen", font=("Arial", 10, "bold"))
        login_btn.pack(side=tk.RIGHT, padx=(0, 10))
        
        # Принудительное обновление окна
        login_window.update()
        login_window.focus_set()
    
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
                self.mode_var.set("🔗 Режим: Підключено до сервера")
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
        self.mode_var.set("🎮 Режим: Демо (локальні файли)")
    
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
        
        # Показуємо інформацію про файл
        if not messagebox.askyesno("Підтвердження", f"Вивантажити файл:\n\n• {file_name}\n\nПродовжити?"):
            return
        
        if self.auth_token == "demo_token":
            # Демо режим - створюємо демо файл
            save_folder = filedialog.askdirectory(
                title="Виберіть папку для збереження файлу"
            )
            if save_folder:
                self.download_demo_files(save_folder, [file_name])
            return
        
        # Вибір місця для збереження файлу
        save_path = filedialog.asksaveasfilename(
            title="Зберегти файл як",
            initialfile=file_name,
            defaultextension=".*"
        )
        
        if not save_path:
            return
        
        # Створюємо папку, якщо вона не існує
        save_dir = os.path.dirname(save_path)
        try:
            os.makedirs(save_dir, exist_ok=True)
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося створити папку: {str(e)}")
            return
        
        try:
            headers = {"Authorization": f"Bearer {self.auth_token}"}
            response = requests.get(f"{self.api_base}/files/download/{file_name}", 
                                  headers=headers, timeout=30)
            
            if response.status_code == 200:
                with open(save_path, 'wb') as f:
                    f.write(response.content)
                messagebox.showinfo("Успіх", f"Файл збережено: {save_path}")
            elif response.status_code == 404:
                messagebox.showerror("Помилка", f"Файл '{file_name}' не знайдено на сервері.\n\nМожливо, ви працюєте в демо режимі?\nСпробуйте увійти через 'Демо режим'.")
            else:
                messagebox.showerror("Помилка", f"Помилка сервера: {response.status_code}\n\nСпробуйте увійти через 'Демо режим'.")
                
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Помилка", f"Помилка підключення до сервера: {str(e)}\n\nСпробуйте увійти через 'Демо режим'.")
    
    def download_all_files(self):
        """Масове вивантаження всіх файлів"""
        if not self.filtered_files:
            messagebox.showwarning("Попередження", "Немає файлів для вивантаження")
            return
        
        # Показуємо список файлів для завантаження
        file_list = "\n".join([f"• {file['name']} ({file['type']})" for file in self.filtered_files])
        
        if not messagebox.askyesno("Підтвердження", 
                                 f"Вивантажити {len(self.filtered_files)} файлів:\n\n{file_list}\n\nПродовжити?"):
            return
        
        # Вибір папки для збереження (з можливістю створення нової)
        save_folder = filedialog.askdirectory(
            title="Виберіть папку для збереження всіх файлів\n(можете створити нову папку)"
        )
        
        if not save_folder:
            return
        
        # Створюємо папку, якщо вона не існує
        try:
            os.makedirs(save_folder, exist_ok=True)
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося створити папку: {str(e)}")
            return
        
        if self.auth_token == "demo_token":
            # Демо режим - створюємо демо файли
            self.download_demo_files(save_folder)
            return
        
        # Прогрес бар
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Вивантаження файлів")
        progress_window.geometry("400x150")
        progress_window.resizable(False, False)
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        # Центрування
        progress_window.geometry("+%d+%d" % (self.root.winfo_rootx() + 100, self.root.winfo_rooty() + 100))
        
        ttk.Label(progress_window, text="Вивантаження файлів...", font=("Arial", 12)).pack(pady=10)
        
        progress_var = tk.DoubleVar()
        file_count = len(self.filtered_files)
        progress_bar = ttk.Progressbar(progress_window, variable=progress_var, maximum=file_count)
        progress_bar.pack(fill=tk.X, padx=20, pady=10)
        
        status_label = ttk.Label(progress_window, text="Підготовка...")
        status_label.pack(pady=5)
        
        # Запуск в окремому потоці
        def download_thread():
            success_count = 0
            error_count = 0
            
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                
                for i, file in enumerate(self.filtered_files):
                    file_name = file["name"]
                    status_label.config(text=f"Вивантаження: {file_name}")
                    progress_window.update()
                    
                    try:
                        response = requests.get(f"{self.api_base}/files/download/{file_name}", 
                                              headers=headers, timeout=30)
                        
                        if response.status_code == 200:
                            file_path = os.path.join(save_folder, file_name)
                            with open(file_path, 'wb') as f:
                                f.write(response.content)
                            success_count += 1
                        else:
                            error_count += 1
                            
                    except requests.exceptions.RequestException:
                        error_count += 1
                    
                    # Оновлення прогрес бару
                    progress_var.set(i + 1)
                    progress_window.update()
                
                # Закриття вікна прогресу
                progress_window.destroy()
                
                # Повідомлення про результат
                if error_count == 0:
                    messagebox.showinfo("Успіх", f"Всі {success_count} файлів успішно вивантажено!\nПапка: {save_folder}")
                else:
                    messagebox.showwarning("Завершено", 
                                         f"Вивантажено: {success_count} файлів\nПомилок: {error_count}\nПапка: {save_folder}")
                    
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("Помилка", f"Помилка масового вивантаження: {str(e)}")
        
        # Запуск потоку
        thread = threading.Thread(target=download_thread)
        thread.daemon = True
        thread.start()
    
    def download_demo_files(self, save_folder, specific_files=None):
        """Створення демо файлів для тестування"""
        try:
            # Створюємо демо файли
            demo_files = {
                "lecture_math.txt": "Лекція з математики\n\nТема: Диференціальне числення\n\n1. Похідна функції\n2. Правила диференціювання\n3. Застосування похідних",
                "homework.py": "#!/usr/bin/env python3\n# Домашнє завдання з програмування\n\nprint('Hello, World!')\n\n# Завдання: створити функцію для обчислення факторіалу\ndef factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n - 1)\n\n# Тестування\nfor i in range(5):\n    print(f'{i}! = {factorial(i)}')",
                "diagram.jpg": "Це демо зображення діаграми.\n\nУ реальному режимі тут було б зображення JPG файлу.",
                "notes.txt": "Нотатки з лекції\n\n- Важливі моменти\n- Формули\n- Приклади\n\nПотрібно повторити:\n1. Інтеграли\n2. Ліміти\n3. Ряди"
            }
            
            # Якщо вказані конкретні файли, створюємо тільки їх
            if specific_files:
                files_to_create = {name: content for name, content in demo_files.items() if name in specific_files}
            else:
                files_to_create = demo_files
            
            created_count = 0
            for file_name, content in files_to_create.items():
                file_path = os.path.join(save_folder, file_name)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                created_count += 1
            
            if specific_files:
                messagebox.showinfo("Успіх", f"Створено {created_count} демо файл(ів)!\nПапка: {save_folder}")
            else:
                messagebox.showinfo("Успіх", f"Створено {created_count} демо файлів!\nПапка: {save_folder}")
            
        except Exception as e:
            messagebox.showerror("Помилка", f"Помилка створення демо файлів: {str(e)}")
    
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
