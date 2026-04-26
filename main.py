import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary")
        self.root.geometry("800x500")

        # Хранилище всех записей
        self.all_records = []
        # Текущий отфильтрованный список
        self.filtered_records = []

        # Создание интерфейса
        self.create_input_frame()
        self.create_treeview()
        self.create_filter_frame()
        self.create_button_frame()

        # Загрузка данных из файла при старте (если есть)
        self.load_from_file()

    # ---------- Ввод данных ----------
    def create_input_frame(self):
        frame = tk.LabelFrame(self.root, text="Новая запись", padx=10, pady=10)
        frame.pack(fill="x", padx=10, pady=5)

        # Дата
        tk.Label(frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="w")
        self.date_entry = tk.Entry(frame, width=15)
        self.date_entry.grid(row=0, column=1, padx=5, pady=2)

        # Температура
        tk.Label(frame, text="Температура (°C):").grid(row=0, column=2, sticky="w", padx=(10,0))
        self.temp_entry = tk.Entry(frame, width=8)
        self.temp_entry.grid(row=0, column=3, padx=5, pady=2)

        # Описание
        tk.Label(frame, text="Описание:").grid(row=0, column=4, sticky="w", padx=(10,0))
        self.desc_entry = tk.Entry(frame, width=20)
        self.desc_entry.grid(row=0, column=5, padx=5, pady=2)

        # Осадки (Checkbutton)
        self.precipitation_var = tk.BooleanVar()
        self.precipitation_cb = tk.Checkbutton(frame, text="Осадки", variable=self.precipitation_var)
        self.precipitation_cb.grid(row=0, column=6, padx=10)

        # Кнопка добавления
        self.add_btn = tk.Button(frame, text="Добавить запись", command=self.add_record, bg="lightgreen")
        self.add_btn.grid(row=0, column=7, padx=10)

    # ---------- Таблица для отображения записей ----------
    def create_treeview(self):
        frame = tk.Frame(self.root)
        frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Скроллбар
        scrollbar = ttk.Scrollbar(frame)
        scrollbar.pack(side="right", fill="y")

        self.tree = ttk.Treeview(frame, columns=("date", "temp", "desc", "precip"), show="headings", yscrollcommand=scrollbar.set)
        self.tree.heading("date", text="Дата")
        self.tree.heading("temp", text="Температура (°C)")
        self.tree.heading("desc", text="Описание")
        self.tree.heading("precip", text="Осадки")
        self.tree.column("date", width=100)
        self.tree.column("temp", width=100)
        self.tree.column("desc", width=250)
        self.tree.column("precip", width=80)

        self.tree.pack(fill="both", expand=True)
        scrollbar.config(command=self.tree.yview)

    # ---------- Фильтрация ----------
    def create_filter_frame(self):
        frame = tk.LabelFrame(self.root, text="Фильтрация", padx=10, pady=10)
        frame.pack(fill="x", padx=10, pady=5)

        # Фильтр по дате
        tk.Label(frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="w")
        self.filter_date_entry = tk.Entry(frame, width=15)
        self.filter_date_entry.grid(row=0, column=1, padx=5)

        # Фильтр по температуре (выше заданного значения)
        tk.Label(frame, text="Температура выше (°C):").grid(row=0, column=2, sticky="w", padx=(10,0))
        self.filter_temp_entry = tk.Entry(frame, width=8)
        self.filter_temp_entry.grid(row=0, column=3, padx=5)

        # Кнопки
        self.filter_btn = tk.Button(frame, text="Применить фильтр", command=self.apply_filter)
        self.filter_btn.grid(row=0, column=4, padx=10)
        self.reset_filter_btn = tk.Button(frame, text="Сбросить фильтр", command=self.reset_filter)
        self.reset_filter_btn.grid(row=0, column=5)

    # ---------- Кнопки сохранения/загрузки ----------
    def create_button_frame(self):
        frame = tk.Frame(self.root)
        frame.pack(fill="x", padx=10, pady=5)

        self.save_btn = tk.Button(frame, text="Сохранить в JSON", command=self.save_to_json, bg="lightblue")
        self.save_btn.pack(side="left", padx=5)

        self.load_btn = tk.Button(frame, text="Загрузить из JSON", command=self.load_from_json, bg="lightyellow")
        self.load_btn.pack(side="left", padx=5)

    # ---------- Валидация и добавление записи ----------
    def add_record(self):
        date = self.date_entry.get().strip()
        temp = self.temp_entry.get().strip()
        desc = self.desc_entry.get().strip()
        precip = self.precipitation_var.get()

        # Проверки
        if not date or not temp or not desc:
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены!")
            return

        # Проверка формата даты
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД (например, 2025-03-20)")
            return

        # Проверка температуры
        try:
            temp_val = float(temp)
        except ValueError:
            messagebox.showerror("Ошибка", "Температура должна быть числом!")
            return

        # Описание не пустое уже проверено
        record = {
            "date": date,
            "temperature": temp_val,
            "description": desc,
            "precipitation": precip
        }
        self.all_records.append(record)
        # После добавления обновляем отображение с учётом текущего фильтра
        self.apply_filter()
        # Очистка полей ввода
        self.date_entry.delete(0, tk.END)
        self.temp_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.precipitation_var.set(False)

        messagebox.showinfo("Успех", "Запись добавлена!")

    # ---------- Фильтрация ----------
    def apply_filter(self):
        filter_date = self.filter_date_entry.get().strip()
        filter_temp_str = self.filter_temp_entry.get().strip()

        filtered = self.all_records[:]

        # Фильтр по дате
        if filter_date:
            filtered = [r for r in filtered if r["date"] == filter_date]

        # Фильтр по температуре выше
        if filter_temp_str:
            try:
                temp_min = float(filter_temp_str)
                filtered = [r for r in filtered if r["temperature"] > temp_min]
            except ValueError:
                messagebox.showerror("Ошибка", "Поле 'Температура выше' должно быть числом!")
                return

        self.filtered_records = filtered
        self.refresh_treeview()

    def reset_filter(self):
        self.filter_date_entry.delete(0, tk.END)
        self.filter_temp_entry.delete(0, tk.END)
        self.filtered_records = self.all_records[:]
        self.refresh_treeview()

    def refresh_treeview(self):
        # Очистка таблицы
        for row in self.tree.get_children():
            self.tree.delete(row)
        # Заполнение отфильтрованными записями
        for rec in self.filtered_records:
            precip_str = "Да" if rec["precipitation"] else "Нет"
            self.tree.insert("", tk.END, values=(
                rec["date"],
                rec["temperature"],
                rec["description"],
                precip_str
            ))

    # ---------- Работа с JSON ----------
    def save_to_json(self):
        try:
            with open("weather_data.json", "w", encoding="utf-8") as f:
                json.dump(self.all_records, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Сохранение", "Данные успешно сохранены в weather_data.json")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {e}")

    def load_from_json(self):
        try:
            with open("weather_data.json", "r", encoding="utf-8") as f:
                self.all_records = json.load(f)
            self.reset_filter()  # после загрузки сбрасываем фильтр
            messagebox.showinfo("Загрузка", f"Загружено {len(self.all_records)} записей")
        except FileNotFoundError:
            messagebox.showwarning("Загрузка", "Файл weather_data.json не найден. Начните с пустого дневника.")
            self.all_records = []
            self.reset_filter()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при загрузке: {e}")

    def load_from_file(self):
        """Автоматическая загрузка при запуске, если файл существует"""
        try:
            with open("weather_data.json", "r", encoding="utf-8") as f:
                self.all_records = json.load(f)
            self.reset_filter()
        except FileNotFoundError:
            pass

# Запуск приложения
if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()