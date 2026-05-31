from datetime import datetime
import tkinter as tk
from tkinter import messagebox
import matplotlib

matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

from dataset import df

MY_MARKER = 'v'


class ScatterApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Задание 2: Точечный график")
        self.root.geometry("900x650")

        if df is None:
            messagebox.showerror(
                "Ошибка", "Не удалось загрузить данные из dataset.py!"
            )
            self.root.destroy()
            return

        self.numeric_cols = list(
            df.select_dtypes(include=['int64', 'float64']).columns
        )

        if len(self.numeric_cols) < 2:
            messagebox.showerror(
                "Ошибка", "В датасете должно быть как минимум 2 числовых столбца!"
            )
            self.root.destroy()
            return

        self.current_x = self.numeric_cols[0]
        self.current_y = self.numeric_cols[1]

        self.left_frame = tk.Frame(
            root, width=150, bg="#f0f0f0"
        )
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        self.main_frame = tk.Frame(root)
        self.main_frame.pack(side=tk.TOP, expand=True, fill=tk.BOTH)

        self.bottom_frame = tk.Frame(
            root, height=100, bg="#f0f0f0"
        )
        self.bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

        self.y_buttons = {}
        self.x_buttons = {}

        self.create_interface()

        self.fig, self.ax = plt.subplots(figsize=(6, 4.5))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.main_frame)
        self.canvas.get_tk_widget().pack(expand=True, fill=tk.BOTH)

        self.update_plot()

    def create_interface(self):
        tk.Label(
            self.left_frame, text="Ось Y", font=("Arial", 10, "bold"), bg="#f0f0f0"
        ).pack(anchor="w", pady=5)
        for col in self.numeric_cols:
            btn = tk.Button(
                self.left_frame,
                text=col,
                width=15,
                command=lambda c=col: self.set_y(c),
            )
            btn.pack(anchor="w", pady=2, padx=5)
            self.y_buttons[col] = btn

        tk.Label(
            self.bottom_frame,
            text="Ось X:",
            font=("Arial", 10, "bold"),
            bg="#f0f0f0",
        ).pack(side=tk.LEFT, padx=5)
        for col in self.numeric_cols:
            btn = tk.Button(
                self.bottom_frame,
                text=col,
                width=15,
                command=lambda c=col: self.set_x(c),
            )
            btn.pack(side=tk.LEFT, padx=2)
            self.x_buttons[col] = btn

        save_btn = tk.Button(
            self.bottom_frame,
            text="Сохранить",
            bg="#4CAF50",
            fg="white",
            width=12,
            font=("Arial", 9, "bold"),
            command=self.save_chart,
        )
        save_btn.pack(side=tk.RIGHT, padx=10)

    def set_x(self, column):
        """Переключает активную колонку для оси X"""
        self.current_x = column
        self.update_plot()

    def set_y(self, column):
        """Переключает active колонку для оси Y"""
        self.current_y = column
        self.update_plot()

    def update_plot(self):
        """Перестраивает точечный график при изменении выбора"""
        self.ax.clear()

        for col, btn in self.x_buttons.items():
            btn.configure(bg="#90EE90" if col == self.current_x else "SystemButtonFace")
        for col, btn in self.y_buttons.items():
            btn.configure(bg="#90EE90" if col == self.current_y else "SystemButtonFace")

        plot_data = df[[self.current_x, self.current_y]].dropna()

        self.ax.scatter(
            plot_data[self.current_x],
            plot_data[self.current_y],
            marker=MY_MARKER,
            color='blue',
            alpha=0.7,
            edgecolors='black',
        )

        self.ax.set_xlabel(self.current_x, fontsize=10)
        self.ax.set_ylabel(self.current_y, fontsize=10)
        self.ax.set_title(
            f"Зависимость: {self.current_y} от {self.current_x}",
            fontsize=12,
            fontweight='bold',
        )
        self.ax.grid(True, linestyle='--', alpha=0.6)

        self.canvas.draw()

    def save_chart(self):
        """Сохраняет график в файл с текущей датой и временем в названии"""
        now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"scatter_{now}.png"
        try:
            self.fig.savefig(filename, dpi=300, bbox_inches='tight')
            messagebox.showinfo(
                "Успех", f"График успешно сохранен как:\n{filename}"
            )
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить график: {e}")


if __name__ == '__main__':
    root = tk.Tk()
    app = ScatterApp(root)
    root.mainloop()