#!/usr/bin/env python3
"""
KnowledgeDesk - Desktop Client
Система для роботи з віддаленою папкою з файлами
Варіант 3: .py, .jpg файли, сортування за назвою, фільтр .txt, .jpg
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests
import os
import shutil
import json
import threading
from datetime import datetime
from PIL import Image, ImageTk
import io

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
        self.update_auth_status()
        # Очищаем таблицу при запуске
        self.update_file_table()
        # Показываем приветственное сообщение
        self.status_var.set("Ласкаво просимо! Оберіть спосіб авторизації.")
    
    def setup_ui(self):
        """Налаштування інтерфейсу"""
        # Головне меню
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Меню авторизації
        auth_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Авторизація", menu=auth_menu)
        auth_menu.add_command(label="Увійти", command=self.show_login_dialog)
        auth_menu.add_command(label="Вийти", command=self.logout)
        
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
        
        # Панель авторизації
        auth_frame = ttk.LabelFrame(main_frame, text="Авторизація")
        auth_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Статус користувача
        self.user_status_var = tk.StringVar(value="Не авторизований")
        ttk.Label(auth_frame, textvariable=self.user_status_var, font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=10, pady=5)
        
        # Кнопки авторизації
        auth_buttons_frame = ttk.Frame(auth_frame)
        auth_buttons_frame.pack(side=tk.RIGHT, padx=10, pady=5)
        
        self.login_btn = ttk.Button(auth_buttons_frame, text="Увійти", command=self.show_login_dialog)
        self.login_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.logout_btn = ttk.Button(auth_buttons_frame, text="Вийти", command=self.logout, state=tk.DISABLED)
        self.logout_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        
        # Панель інструментів - розділена на рядки
        toolbar = ttk.Frame(main_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        # Перший рядок - основні операції
        row1 = ttk.Frame(toolbar)
        row1.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(row1, text="🔄 Оновити", command=self.refresh_files).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(row1, text="🗑️ Очистити список", command=self.clear_file_list).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(row1, text="📤 Завантажити", command=self.upload_file).pack(side=tk.LEFT, padx=(0, 5))
        
        # Розділювач
        ttk.Separator(row1, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # Другий рядок - вивантаження
        row2 = ttk.Frame(toolbar)
        row2.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(row2, text="📥 Вивантаження:", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(row2, text="📥 Вивантажити вибрані", command=self.download_selected_files).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(row2, text="📥 Вивантажити всі", command=self.download_all_files).pack(side=tk.LEFT, padx=(0, 5))
        
        # Третій рядок - видалення
        row3 = ttk.Frame(toolbar)
        row3.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(row3, text="🗑️ Видалення:", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(row3, text="🗑️ Видалити вибрані", command=self.delete_selected_files).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(row3, text="🗑️ Видалити всі", command=self.delete_all_files).pack(side=tk.LEFT, padx=(0, 5))
        
        # Четвертий рядок - фільтри та сортування
        row4 = ttk.Frame(toolbar)
        row4.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(row4, text="🔍 Фільтр:", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        self.filter_var = tk.StringVar(value="Всі файли")
        filter_combo = ttk.Combobox(row4, textvariable=self.filter_var, 
                                   values=["Всі файли", "Тільки .txt", "Тільки .jpg", "Тільки .py"], 
                                   state="readonly", width=15)
        filter_combo.pack(side=tk.LEFT, padx=(0, 10))
        filter_combo.bind("<<ComboboxSelected>>", self.apply_filter)
        
        ttk.Label(row4, text="📊 Сортування:", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(20, 5))
        self.sort_var = tk.StringVar(value="Назва ↑")
        sort_combo = ttk.Combobox(row4, textvariable=self.sort_var,
                                 values=["Назва ↑", "Назва ↓", "Розмір ↑", "Розмір ↓", "Дата ↑", "Дата ↓"], 
                                 state="readonly", width=12)
        sort_combo.pack(side=tk.LEFT, padx=(0, 10))
        sort_combo.bind("<<ComboboxSelected>>", self.apply_filter)
        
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
        columns = ("Вибрати", "Назва", "Тип", "Розмір", "Дата створення", "Дата зміни", "Завантажив", "Редагував")
        self.file_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Налаштування колонок
        for col in columns:
            self.file_tree.heading(col, text=col, command=lambda c=col: self.sort_by_column(c))
            if col == "Вибрати":
                self.file_tree.column(col, width=80, minwidth=60)
            else:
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
        self.file_tree.bind("<Button-1>", self.on_file_click)
    
    def setup_preview_panel(self, parent):
        """Налаштування панелі перегляду"""
        preview_frame = ttk.LabelFrame(parent, text="Перегляд файлу", height=200)
        preview_frame.pack(fill=tk.X, pady=(10, 0))
        preview_frame.pack_propagate(False)
        
        # Текстовий перегляд
        self.preview_text = tk.Text(preview_frame, height=8, wrap=tk.WORD)
        self.preview_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Перегляд зображень
        self.preview_image = ttk.Label(preview_frame)
        self.preview_image.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def show_login_dialog(self):
        """Діалог авторизації"""
        login_window = tk.Toplevel(self.root)
        login_window.title("Авторизація - KnowledgeDesk")
        login_window.geometry("450x400")
        login_window.resizable(False, False)
        login_window.transient(self.root)
        login_window.grab_set()
        
        # Центрування
        login_window.geometry("+%d+%d" % (self.root.winfo_rootx() + 50, self.root.winfo_rooty() + 50))
        
        # Заголовок
        title_frame = ttk.Frame(login_window)
        title_frame.pack(fill=tk.X, padx=20, pady=20)
        
        ttk.Label(title_frame, text="🔐 KnowledgeDesk", font=("Arial", 18, "bold")).pack()
        ttk.Label(title_frame, text="Вхід в систему", font=("Arial", 12)).pack(pady=(5, 0))
        
        # Основной контент
        content_frame = ttk.Frame(login_window)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Сервер
        server_frame = ttk.LabelFrame(content_frame, text="Налаштування сервера")
        server_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(server_frame, text="Адреса сервера:").pack(anchor=tk.W, padx=10, pady=(10, 5))
        self.server_var = tk.StringVar(value="http://localhost:5001")
        server_entry = ttk.Entry(server_frame, textvariable=self.server_var, font=("Arial", 10))
        server_entry.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Данные пользователя
        user_frame = ttk.LabelFrame(content_frame, text="Дані користувача")
        user_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Логін
        ttk.Label(user_frame, text="Логін:").pack(anchor=tk.W, padx=10, pady=(10, 5))
        self.username_var = tk.StringVar(value="student")
        username_entry = ttk.Entry(user_frame, textvariable=self.username_var, font=("Arial", 10))
        username_entry.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Пароль
        ttk.Label(user_frame, text="Пароль:").pack(anchor=tk.W, padx=10, pady=(0, 5))
        self.password_var = tk.StringVar(value="password")
        password_entry = ttk.Entry(user_frame, textvariable=self.password_var, show="*", font=("Arial", 10))
        password_entry.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Кнопки
        button_frame = ttk.Frame(content_frame)
        button_frame.pack(fill=tk.X, pady=20)
        
        # Левая группа кнопок
        left_buttons = ttk.Frame(button_frame)
        left_buttons.pack(side=tk.LEFT)
        
        
        # Правая группа кнопок
        right_buttons = ttk.Frame(button_frame)
        right_buttons.pack(side=tk.RIGHT)
        
        cancel_btn = ttk.Button(right_buttons, text="❌ Скасувати", command=login_window.destroy)
        cancel_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        login_btn = ttk.Button(right_buttons, text="✅ Увійти", command=lambda: self.login(login_window))
        login_btn.pack(side=tk.LEFT)
        
        # Подсказка
        hint_frame = ttk.Frame(login_window)
        hint_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        hint_text = "💡 Для демо режиму натисніть 'Демо режим'\nДля роботи з сервером введіть дані та натисніть 'Увійти'"
        ttk.Label(hint_frame, text=hint_text, font=("Arial", 9), foreground="gray").pack()
        
        # Фокус на поле логина
        username_entry.focus_set()
        
        # Привязка Enter к кнопке входа
        login_window.bind('<Return>', lambda e: self.login(login_window))
        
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
                # Очищаем старые данные перед загрузкой новых
                self.files = []
                self.filtered_files = []
                self.update_file_table()
                login_window.destroy()
                self.refresh_files()
                self.update_auth_status()
                self.status_var.set(f"Успішний вхід як: {username}")
                messagebox.showinfo("Успіх", f"Вітаємо, {username}!")
            else:
                messagebox.showerror("Помилка авторизації", "Невірний логін або пароль")
                
        except requests.exceptions.RequestException:
            messagebox.showerror("Помилка", "Не вдалося підключитися до сервера")
    
    
    def logout(self):
        """Выход из системы"""
        if messagebox.askyesno("Підтвердження", "Вийти з системи?"):
            self.auth_token = None
            self.current_user = None
            self.files = []
            self.filtered_files = []
            self.update_file_table()
            self.update_auth_status()
            self.status_var.set("Вихід виконано")
            # Очищаем таблицу файлов
            for item in self.file_tree.get_children():
                self.file_tree.delete(item)
            
            # Очистка панели перегляду
            self.preview_text.delete(1.0, tk.END)
            self.preview_image.config(image="")
    
    def update_auth_status(self):
        """Обновление статуса авторизации"""
        if self.auth_token:
            self.user_status_var.set(f"👤 Увійшли як: {self.current_user}")
            self.login_btn.config(state=tk.DISABLED)
            self.logout_btn.config(state=tk.NORMAL)
        else:
            self.user_status_var.set("❌ Не авторизований")
            self.login_btn.config(state=tk.NORMAL)
            self.logout_btn.config(state=tk.DISABLED)
    
    
    def refresh_files(self):
        """Оновлення списку файлів"""
        if not self.auth_token:
            messagebox.showwarning("Попередження", "Спочатку увійдіть в систему")
            return
        
        # Очищаем старый список перед загрузкой нового
        self.files = []
        self.filtered_files = []
        
        try:
            headers = {"Authorization": f"Bearer {self.auth_token}"}
            response = requests.get(f"{self.api_base}/files", headers=headers, timeout=10)
            
            if response.status_code == 200:
                self.files = response.json()
                self.apply_filter()
                self.status_var.set(f"Файли оновлено ({len(self.files)} файлів)")
            else:
                # Если не удалось загрузить, очищаем таблицу
                self.update_file_table()
                messagebox.showerror("Помилка", "Не вдалося завантажити файли")
                
        except requests.exceptions.RequestException:
            messagebox.showerror("Помилка", "Помилка підключення до сервера")
    
    def apply_filter(self, event=None):
        """Застосування фільтра та сортування"""
        filter_value = self.filter_var.get()
        
        # Применяем фильтр
        if filter_value == "Всі файли":
            self.filtered_files = self.files.copy()
        elif filter_value == "Тільки .txt":
            self.filtered_files = [f for f in self.files if f["type"] == "txt"]
        elif filter_value == "Тільки .jpg":
            self.filtered_files = [f for f in self.files if f["type"] == "jpg"]
        elif filter_value == "Тільки .py":
            self.filtered_files = [f for f in self.files if f["type"] == "py"]
        
        # Применяем сортировку
        sort_value = self.sort_var.get()
        
        if sort_value == "Назва ↑":
            self.filtered_files.sort(key=lambda x: x["name"].lower())
        elif sort_value == "Назва ↓":
            self.filtered_files.sort(key=lambda x: x["name"].lower(), reverse=True)
        elif sort_value == "Розмір ↑":
            self.filtered_files.sort(key=lambda x: x["size"])
        elif sort_value == "Розмір ↓":
            self.filtered_files.sort(key=lambda x: x["size"], reverse=True)
        elif sort_value == "Дата ↑":
            self.filtered_files.sort(key=lambda x: x["created"])
        elif sort_value == "Дата ↓":
            self.filtered_files.sort(key=lambda x: x["created"], reverse=True)
        
        self.update_file_table()
    
    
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
                "☐",  # Чекбокс (пустой)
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
    
    def on_file_click(self, event):
        """Обробка кліку по файлу"""
        # Получаем информацию о клике
        item = self.file_tree.identify_row(event.y)
        column = self.file_tree.identify_column(event.x)
        
        if item and column:
            # Если клик по колонке "Вибрати" (первая колонка)
            if column == "#1":
                values = self.file_tree.item(item)["values"]
                if values and len(values) > 0:
                    # Переключаем чекбокс
                    if values[0] == "☐":
                        values = list(values)
                        values[0] = "☑"
                        self.file_tree.item(item, values=values)
                    else:
                        values = list(values)
                        values[0] = "☐"
                        self.file_tree.item(item, values=values)
            else:
                # Обычный клик по файлу - показываем превью
                selection = self.file_tree.selection()
                if selection:
                    item = self.file_tree.item(selection[0])
                    values = item["values"]
                    if values and len(values) > 1:
                        file_name = values[1]  # Назва файла теперь во второй колонке
                        file_type = values[2]  # Тип файла теперь в третьей колонке
                        self.preview_file(file_name, file_type)
    
    def on_file_double_click(self, event):
        """Обробка подвійного кліку по файлу"""
        selection = self.file_tree.selection()
        if selection:
            item = self.file_tree.item(selection[0])
            values = item["values"]
            if values and len(values) > 2:
                file_name = values[1]  # Назва файла теперь во второй колонке
                file_type = values[2]  # Тип файла теперь в третьей колонке
                self.preview_file(file_name, file_type)
    
    def preview_file(self, file_name, file_type):
        """Перегляд файлу"""
        # Очищення панелі перегляду
        self.preview_text.delete(1.0, tk.END)
        self.preview_image.config(image="")
        
        if not self.auth_token:
            self.preview_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            self.preview_image.pack_forget()
            self.preview_text.insert(1.0, "Для перегляду файлів потрібно увійти в систему")
            return
        
        
        # Режим с сервером
        if file_type in ["py", "txt"]:
            # Текстовий перегляд
            self.preview_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            self.preview_image.pack_forget()
            
            # Завантаження контенту з сервера
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.get(f"{self.api_base}/files/preview/{file_name}", 
                                      headers=headers, timeout=10)
                
                if response.status_code == 200:
                    content = response.text
                    self.preview_text.insert(1.0, content)
                else:
                    self.preview_text.insert(1.0, f"Не вдалося завантажити файл: {file_name}")
                    
            except requests.exceptions.RequestException:
                self.preview_text.insert(1.0, f"Помилка підключення до сервера")
            
        elif file_type == "jpg":
            # Перегляд зображення
            self.preview_text.pack_forget()
            self.preview_image.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            # Завантаження зображення з сервера
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.get(f"{self.api_base}/files/preview/{file_name}", 
                                      headers=headers, timeout=10)
                
                if response.status_code == 200:
                    image_data = response.content
                    image = Image.open(io.BytesIO(image_data))
                    # Масштабирование изображения
                    image.thumbnail((400, 300), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(image)
                    self.preview_image.config(image=photo)
                    self.preview_image.image = photo  # Збереження посилання
                else:
                    self.preview_image.config(text=f"Не вдалося завантажити зображення: {file_name}")
                    
            except requests.exceptions.RequestException:
                self.preview_image.config(text="Помилка підключення до сервера")
            except Exception as e:
                self.preview_image.config(text=f"Помилка обробки зображення: {str(e)}")
    
    def upload_file(self):
        """Завантаження файлу"""
        if not self.auth_token:
            messagebox.showwarning("Попередження", "Спочатку увійдіть в систему")
            return
        
            
        file_path = filedialog.askopenfilename(
            title="Виберіть файл для завантаження",
            filetypes=[("Всі файли", "*.*"), ("Python файли", "*.py"), ("Зображення", "*.jpg"), ("Текстові файли", "*.txt")]
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.post(f"{self.api_base}/files/upload", 
                                       files=files, headers=headers, timeout=30)
            
            if response.status_code == 200:
                messagebox.showinfo("Успіх", "Файл завантажено. Натисніть 'Оновити' для оновлення списку.")
            else:
                messagebox.showerror("Помилка", "Не вдалося завантажити файл")
                
        except requests.exceptions.RequestException:
            messagebox.showerror("Помилка", "Помилка підключення до сервера")
    
    
    def download_all_files(self):
        """Массовая выгрузка всех файлов"""
        if not self.auth_token:
            messagebox.showwarning("Попередження", "Спочатку увійдіть в систему")
            return
            
        if not self.filtered_files:
            messagebox.showwarning("Попередження", "Немає файлів для вивантаження")
            return
        
        # Выбираем папку для сохранения
        save_folder = filedialog.askdirectory(
            title="Виберіть папку для збереження всіх файлів"
        )
        
        if not save_folder:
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
    
    
    def download_selected_files(self):
        """Вивантаження вибраних файлів"""
        if not self.auth_token:
            messagebox.showwarning("Попередження", "Спочатку увійдіть в систему")
            return
        
        # Собираем выбранные файлы
        selected_files = []
        for item in self.file_tree.get_children():
            values = self.file_tree.item(item)["values"]
            if values and len(values) > 0 and values[0] == "☑":  # Если чекбокс отмечен
                file_name = values[1]  # Назва файла
                file_type = values[2]  # Тип файла
                selected_files.append({"name": file_name, "type": file_type})
        
        if not selected_files:
            messagebox.showwarning("Попередження", "Виберіть файли для вивантаження (поставте галочки)")
            return
        
        # Выбираем папку для сохранения
        save_folder = filedialog.askdirectory(title="Виберіть папку для збереження файлів")
        if not save_folder:
            return
        
        success_count = 0
        error_count = 0
        
        
        # Режим с сервером
        for file_info in selected_files:
            file_name = file_info["name"]
            file_type = file_info["type"]
            
            try:
                # Определяем правильное расширение файла
                if '.' not in file_name:
                    file_name_with_ext = f"{file_name}.{file_type}"
                else:
                    file_name_with_ext = file_name
                
                save_path = os.path.join(save_folder, file_name_with_ext)
                
                # Скачиваем файл с сервера
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.get(f"{self.api_base}/files/download/{file_name}", 
                                      headers=headers, timeout=30)
                
                if response.status_code == 200:
                    with open(save_path, 'wb') as f:
                        f.write(response.content)
                    success_count += 1
                else:
                    error_count += 1
                    print(f"Помилка при завантаженні файлу {file_name}: {response.status_code}")
                    
            except Exception as e:
                error_count += 1
                print(f"Помилка при завантаженні файлу {file_name}: {str(e)}")
        
        # Показываем результат
        if error_count == 0:
            messagebox.showinfo("Успіх", f"Всі вибрані файли збережено в папку: {save_folder}\nЗбережено файлів: {success_count}")
        else:
            messagebox.showwarning("Частково успішно", 
                                 f"Збережено файлів: {success_count}\nПомилок: {error_count}\nПапка: {save_folder}")
    
    def delete_selected_files(self):
        """Видалення вибраних файлів"""
        if not self.auth_token:
            messagebox.showwarning("Попередження", "Спочатку увійдіть в систему")
            return
        
        # Собираем выбранные файлы
        selected_files = []
        for item in self.file_tree.get_children():
            values = self.file_tree.item(item)["values"]
            if values and len(values) > 0 and values[0] == "☑":  # Если чекбокс отмечен
                file_name = values[1]  # Назва файла
                selected_files.append(file_name)
        
        if not selected_files:
            messagebox.showwarning("Попередження", "Виберіть файли для видалення (поставте галочки)")
            return
        
        # Подтверждение удаления
        if len(selected_files) == 1:
            confirm_msg = f"Видалити файл '{selected_files[0]}'?"
        else:
            confirm_msg = f"Видалити {len(selected_files)} файлів?\n\nФайли:\n" + "\n".join(f"• {name}" for name in selected_files)
        
        if not messagebox.askyesno("Підтвердження видалення", confirm_msg):
            return
        
        success_count = 0
        error_count = 0
        
        
        # Режим с сервером
        for file_name in selected_files:
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.delete(f"{self.api_base}/files/{file_name}", 
                                         headers=headers, timeout=10)
                
                if response.status_code == 200:
                    success_count += 1
                else:
                    error_count += 1
                    print(f"Помилка при видаленні файлу {file_name}: {response.status_code}")
                    
            except Exception as e:
                error_count += 1
                print(f"Помилка при видаленні файлу {file_name}: {str(e)}")
        
        # Показываем результат
        if error_count == 0:
            messagebox.showinfo("Успіх", f"Всі вибрані файли видалено\nВидалено файлів: {success_count}\nНатисніть 'Оновити' для оновлення списку.")
        else:
            messagebox.showwarning("Частково успішно", 
                                 f"Видалено файлів: {success_count}\nПомилок: {error_count}\nНатисніть 'Оновити' для оновлення списку.")
    
    def sync_files(self):
        """Синхронізація файлів"""
        if not self.auth_token:
            messagebox.showwarning("Попередження", "Спочатку увійдіть в систему")
            return
        
            
        if not self.sync_folder:
            messagebox.showwarning("Попередження", "Спочатку виберіть папку для синхронізації")
            return
        
        messagebox.showinfo("Синхронізація", "Функція синхронізації буде реалізована в наступній версії")
    
    def clear_file_list(self):
        """Очистка списка файлов"""
        if not self.auth_token:
            messagebox.showwarning("Попередження", "Спочатку увійдіть в систему")
            return
        
        if messagebox.askyesno("Підтвердження", "Очистити список файлів? Це не видалить файли з сервера, а тільки очистить список в програмі."):
            self.files = []
            self.filtered_files = []
            self.update_file_table()
            self.status_var.set("Список файлів очищено")
            messagebox.showinfo("Успіх", "Список файлів очищено. Натисніть 'Оновити' для завантаження актуального списку з сервера.")
    
    def download_selected_files(self):
        """Вивантаження вибраних файлів"""
        if not self.auth_token:
            messagebox.showwarning("Попередження", "Спочатку увійдіть в систему")
            return
        
        # Собираем выбранные файлы
        selected_files = []
        for item in self.file_tree.get_children():
            values = self.file_tree.item(item)["values"]
            if values and values[0] == "☑":  # Если галочка поставлена
                file_name = values[1]  # Назва файла
                file_type = values[2]  # Тип файла
                selected_files.append({"name": file_name, "type": file_type})
        
        if not selected_files:
            messagebox.showwarning("Попередження", "Виберіть файли для вивантаження (поставте галочки)")
            return
        
        # Выбираем папку для сохранения
        save_folder = filedialog.askdirectory(title="Виберіть папку для збереження файлів")
        if not save_folder:
            return
        
        success_count = 0
        error_count = 0
        
        # Режим с сервером
        for file_info in selected_files:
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
            
            save_path = os.path.join(save_folder, file_name)
            
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.get(f"{self.api_base}/files/download/{file_name}", 
                                     headers=headers, timeout=10)
                
                if response.status_code == 200:
                    with open(save_path, 'wb') as f:
                        f.write(response.content)
                    success_count += 1
                else:
                    error_count += 1
                    print(f"Помилка при вивантаженні файлу {file_name}: {response.status_code}")
                    
            except Exception as e:
                error_count += 1
                print(f"Помилка при вивантаженні файлу {file_name}: {str(e)}")
        
        # Показываем результат
        if error_count == 0:
            messagebox.showinfo("Успіх", f"Всі вибрані файли збережено в папку: {save_folder}\nЗбережено файлів: {success_count}")
        else:
            messagebox.showwarning("Частково успішно", 
                                 f"Збережено файлів: {success_count}\nПомилок: {error_count}\nПапка: {save_folder}")
    
    def delete_selected_files(self):
        """Видалення вибраних файлів"""
        if not self.auth_token:
            messagebox.showwarning("Попередження", "Спочатку увійдіть в систему")
            return
        
        # Собираем выбранные файлы
        selected_files = []
        for item in self.file_tree.get_children():
            values = self.file_tree.item(item)["values"]
            if values and values[0] == "☑":  # Если галочка поставлена
                file_name = values[1]  # Назва файла
                selected_files.append(file_name)
        
        if not selected_files:
            messagebox.showwarning("Попередження", "Виберіть файли для видалення (поставте галочки)")
            return
        
        # Подтверждение удаления
        if len(selected_files) == 1:
            confirm_msg = f"Видалити файл '{selected_files[0]}'?"
        else:
            confirm_msg = f"Видалити {len(selected_files)} файлів?\n\nФайли:\n" + "\n".join(f"• {name}" for name in selected_files)
        
        if not messagebox.askyesno("Підтвердження видалення", confirm_msg):
            return
        
        success_count = 0
        error_count = 0
        
        # Режим с сервером
        for file_name in selected_files:
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.delete(f"{self.api_base}/files/{file_name}", 
                                         headers=headers, timeout=10)
                
                if response.status_code == 200:
                    success_count += 1
                else:
                    error_count += 1
                    print(f"Помилка при видаленні файлу {file_name}: {response.status_code}")
                    
            except Exception as e:
                error_count += 1
                print(f"Помилка при видаленні файлу {file_name}: {str(e)}")
        
        # Показываем результат
        if error_count == 0:
            messagebox.showinfo("Успіх", f"Всі вибрані файли видалено\nВидалено файлів: {success_count}")
        else:
            messagebox.showwarning("Частково успішно", 
                                 f"Видалено файлів: {success_count}\nПомилок: {error_count}")
        
        # Обновляем список файлов
        self.refresh_files()
    
    def delete_all_files(self):
        """Видалення всіх файлів"""
        if not self.auth_token:
            messagebox.showwarning("Попередження", "Спочатку увійдіть в систему")
            return
        
        if not self.filtered_files:
            messagebox.showwarning("Попередження", "Немає файлів для видалення")
            return
        
        # Подтверждение удаления всех файлов
        file_count = len(self.filtered_files)
        if file_count == 1:
            confirm_msg = f"Видалити файл '{self.filtered_files[0]['name']}'?"
        else:
            confirm_msg = f"⚠️ ВИДАЛИТИ ВСІ {file_count} ФАЙЛІВ?\n\nЦе дія незворотна!\n\nФайли:\n" + "\n".join(f"• {f['name']}" for f in self.filtered_files[:10])
            if file_count > 10:
                confirm_msg += f"\n... та ще {file_count - 10} файлів"
        
        if not messagebox.askyesno("⚠️ ПІДТВЕРДЖЕННЯ ВИДАЛЕННЯ ВСІХ ФАЙЛІВ", confirm_msg):
            return
        
        success_count = 0
        error_count = 0
        
        # Удаляем все файлы
        for file_info in self.filtered_files:
            file_name = file_info["name"]
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.delete(f"{self.api_base}/files/{file_name}", 
                                         headers=headers, timeout=10)
                
                if response.status_code == 200:
                    success_count += 1
                else:
                    error_count += 1
                    print(f"Помилка при видаленні файлу {file_name}: {response.status_code}")
                    
            except Exception as e:
                error_count += 1
                print(f"Помилка при видаленні файлу {file_name}: {str(e)}")
        
        # Показываем результат
        if error_count == 0:
            messagebox.showinfo("✅ Успіх", f"Всі файли видалено!\nВидалено файлів: {success_count}\nНатисніть 'Оновити' для оновлення списку.")
        else:
            messagebox.showwarning("⚠️ Частково успішно", 
                                 f"Видалено файлів: {success_count}\nПомилок: {error_count}\nНатисніть 'Оновити' для оновлення списку.")
    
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
