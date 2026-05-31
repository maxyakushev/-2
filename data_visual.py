from datetime import datetime
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import matplotlib

matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

from dataset import df

MY_MARKER = 'v'


class VisualApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Задание 3: Визуализация")
        self.root.geometry("1050x750")  # размеры окна

        if df is None:
            messagebox.showerror("Ошибка", "Нет данных из dataset.py!")
            self.root.destroy()
            return

        self.all_columns = list(df.columns)
        self.numeric_cols = []
        self.categorical_cols = []

        for col in self.all_columns:
            if df[col].dtype in ['int64', 'float64']:
                self.numeric_cols.append(col)
            else:
                self.categorical_cols.append(col)

        self.current_x = self.all_columns[0]
        self.current_y = self.all_columns[1] if len(self.all_columns) > 1 else self.all_columns[0]

        self.cmaps = [
            'Accent', 'Blues', 'BrBG', 'BuGn', 'BuPu', 'CMRmap', 'Dark2', 'GnBu',
            'Greens', 'Greys', 'OrRd', 'Oranges', 'PRGn', 'Paired', 'Pastel1',
            'Pastel2', 'PiYG', 'PuBu', 'PuBuGn', 'PuOr', 'PuRd', 'Purples',
            'RdBu', 'RdGy', 'RdYlBu', 'RdYlGn', 'Reds', 'Set1', 'winter'
        ]
        self.current_cmap = 'winter'

        self.top_frame = tk.Frame(root, bg="#e0e0e0", pady=5)
        self.top_frame.pack(side=tk.TOP, fill=tk.X)

        self.left_frame = tk.Frame(root, width=150, bg="#f0f0f0")
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        self.bottom_frame = tk.Frame(root, height=120, bg="#f0f0f0")
        self.bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

        self.main_frame = tk.Frame(root)
        self.main_frame.pack(side=tk.TOP, expand=True, fill=tk.BOTH)

        self.x_buttons_list = []
        self.y_buttons_list = []

        self.create_interface()

        self.fig, self.ax = plt.subplots(figsize=(7, 5))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.main_frame)
        self.canvas.get_tk_widget().pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

        self.update_plot()

    def create_interface(self):
        tk.Label(self.top_frame, text="Палитра (cmap):", bg="#e0e0e0", font=("Arial", 10)).pack(side=tk.LEFT, padx=10)

        self.cmap_combo = ttk.Combobox(self.top_frame, values=self.cmaps, state="readonly", width=15)
        self.cmap_combo.current(self.cmaps.index('winter'))
        self.cmap_combo.pack(side=tk.LEFT, padx=5)
        self.cmap_combo.bind("<<ComboboxSelected>>", self.change_cmap)

        tk.Label(self.left_frame, text="Ось Y", font=("Arial", 10, "bold"), bg="#f0f0f0").pack(anchor="w", pady=5)
        for col in self.all_columns:
            btn = tk.Button(self.left_frame, text=col, width=15, anchor="w", command=lambda c=col: self.set_y(c))
            btn.pack(anchor="w", pady=2, padx=5)
            self.y_buttons_list.append((col, btn))

        tk.Label(self.bottom_frame, text="Ось X:", font=("Arial", 10, "bold"), bg="#f0f0f0").grid(row=0, column=0,
                                                                                                  padx=5, sticky="w")

        btn_x_container = tk.Frame(self.bottom_frame, bg="#f0f0f0")
        btn_x_container.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        for i, col in enumerate(self.all_columns):
            r = i // 6
            c = i % 6
            btn = tk.Button(btn_x_container, text=col, width=13, command=lambda c=col: self.set_x(c))
            btn.grid(row=r, column=c, padx=2, pady=2)
            self.x_buttons_list.append((col, btn))

        save_btn = tk.Button(self.bottom_frame, text="Сохранить", bg="#4CAF50", fg="white", width=12,
                             command=self.save_chart)
        save_btn.grid(row=0, column=2, padx=20, sticky="e")

    def set_x(self, column):
        self.current_x = column
        self.update_plot()

    def set_y(self, column):
        self.current_y = column
        self.update_plot()

    def change_cmap(self, event):
        self.current_cmap = self.cmap_combo.get()
        self.update_plot()

    def update_plot(self):
        self.ax.clear()

        for col, btn in self.x_buttons_list:
            if col == self.current_x:
                btn.configure(bg="#90EE90")
            else:
                btn.configure(bg="SystemButtonFace")

        for col, btn in self.y_buttons_list:
            if col == self.current_y:
                btn.configure(bg="#90EE90")
            else:
                btn.configure(bg="SystemButtonFace")

        try:
            cmap = plt.get_cmap(self.current_cmap)
        except Exception:
            cmap = plt.get_cmap('viridis')

        rotate_labels = False

        if self.current_x == self.current_y and self.current_x in self.numeric_cols:
            plot_data = df[self.current_x].dropna()
            n, bins, patches = self.ax.hist(plot_data, bins=15, edgecolor='black', alpha=0.8)
            for i, patch in enumerate(patches):
                patch.set_facecolor(cmap(i / max(1, len(patches))))
            self.ax.set_title(f"Гистограмма: {self.current_x}")

        elif self.current_x == self.current_y and self.current_x in self.categorical_cols:
            counts = df[self.current_x].dropna().value_counts()
            colors_list = [cmap(i / max(1, len(counts))) for i in range(len(counts))]
            self.ax.pie(counts, labels=counts.index, autopct='%1.1f%%', startangle=90, colors=colors_list,
                        wedgeprops={'edgecolor': 'black'})
            self.ax.set_title(f"Круговая диаграмма: {self.current_x}")

        elif self.current_x in self.categorical_cols and self.current_y in self.numeric_cols:
            grouped = df.groupby(self.current_x)[self.current_y].mean().dropna()
            colors_list = [cmap(i / max(1, len(grouped))) for i in range(len(grouped))]
            self.ax.bar(grouped.index, grouped.values, color=colors_list, edgecolor='black')
            self.ax.set_ylabel(f"Среднее от {self.current_y}")
            self.ax.set_title(f"Столбчатая диаграмма: {self.current_y} по {self.current_x}")
            rotate_labels = True

        elif self.current_x in self.numeric_cols and self.current_y in self.categorical_cols:
            cats = df[self.current_y].dropna().unique()
            box_data = []
            for c in cats:
                box_data.append(df[df[self.current_y] == c][self.current_x].dropna())

            box = self.ax.boxplot(box_data, vert=False, tick_labels=cats, patch_artist=True)
            for i, patch in enumerate(box['boxes']):
                patch.set_facecolor(cmap(i / max(1, len(cats))))
            self.ax.set_xlabel(self.current_x)
            self.ax.set_title(f"Boxplot: {self.current_x} по {self.current_y}")

        else:
            filtered_data = df[[self.current_x, self.current_y]].dropna()
            self.ax.scatter(filtered_data[self.current_x], filtered_data[self.current_y], marker=MY_MARKER,
                            color=cmap(0.6), alpha=0.8, edgecolors='black')
            self.ax.set_xlabel(self.current_x)
            self.ax.set_ylabel(self.current_y)
            self.ax.set_title(f"Точечный график: {self.current_y} от {self.current_x}")
            self.ax.grid(True, linestyle='--', alpha=0.5)
            if self.current_x in self.categorical_cols:
                rotate_labels = True

        if rotate_labels:
            plt.setp(self.ax.get_xticklabels(), rotation=30, ha='right', fontsize=9)
            self.fig.subplots_adjust(left=0.12, right=0.95, top=0.90, bottom=0.25)
        else:
            self.fig.subplots_adjust(left=0.12, right=0.95, top=0.90, bottom=0.15)

        self.canvas.draw()

    def save_chart(self):
        now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"visual_{now}.png"
        try:
            self.fig.savefig(filename, dpi=300, bbox_inches='tight')
            messagebox.showinfo("Готово", f"График сохранен:\n{filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не вышло сохранить: {e}")


if __name__ == '__main__':
    window = tk.Tk()
    app = VisualApp(window)
    window.mainloop()