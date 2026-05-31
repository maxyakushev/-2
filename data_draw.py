from datetime import datetime
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk, colorchooser
import matplotlib

matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

from dataset import df

MY_MARKER = 'v'


class DrawApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Задание 4: Инструменты рисования")
        self.root.geometry("1100x800")

        if df is None:
            messagebox.showerror("Ошибка", "Не удалось загрузить данные!")
            self.root.destroy()
            return

        self.all_columns = list(df.columns)
        self.numeric_cols = list(df.select_dtypes(include=['int64', 'float64']).columns)
        self.categorical_cols = list(df.select_dtypes(include=['object']).columns)

        self.current_x = self.all_columns[0]
        self.current_y = self.all_columns[1] if len(self.all_columns) > 1 else self.all_columns[0]

        self.cmaps = [
            'Accent', 'Blues', 'BrBG', 'BuGn', 'BuPu', 'CMRmap', 'Dark2', 'GnBu',
            'Greens', 'Greys', 'OrRd', 'Oranges', 'PRGn', 'Paired', 'Pastel1',
            'Pastel2', 'PiYG', 'PuBu', 'PuBuGn', 'PuOr', 'PuRd', 'Purples',
            'RdBu', 'RdGy', 'RdYlBu', 'RdYlGn', 'Reds', 'Set1', 'winter'
        ]
        self.current_cmap = 'winter'

        self.is_drawing_mode = False
        self.is_drawing = False
        self.brush_color = "#16354f"
        self.brush_thickness = 9

        self.lines_history = []
        self.current_line_x = []
        self.current_line_y = []
        self.current_line_object = None

        self.top_frame = tk.Frame(root, bg="#e0e0e0", pady=5)
        self.top_frame.pack(side=tk.TOP, fill=tk.X)

        self.left_frame = tk.Frame(root, width=150, bg="#f0f0f0")
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        self.bottom_frame = tk.Frame(root, height=120, bg="#f0f0f0")
        self.bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

        self.main_frame = tk.Frame(root)
        self.main_frame.pack(side=tk.TOP, expand=True, fill=tk.BOTH)

        self.x_buttons = {}
        self.y_buttons = {}

        self.create_interface()

        self.fig, self.ax = plt.subplots(figsize=(7, 5))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.main_frame)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

        self.canvas.mpl_connect('button_press_event', self.on_press)
        self.canvas.mpl_connect('motion_notify_event', self.on_move)
        self.canvas.mpl_connect('button_release_event', self.on_release)

        self.root.bind("<Control-z>", self.undo_last_line)

        self.update_plot()

    def create_interface(self):
        tk.Label(self.top_frame, text="Палитра:", bg="#e0e0e0", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=5)
        self.cmap_combo = ttk.Combobox(self.top_frame, values=self.cmaps, state="readonly", width=12)
        self.cmap_combo.current(self.cmaps.index('winter'))
        self.cmap_combo.pack(side=tk.LEFT, padx=2)
        self.cmap_combo.bind("<<ComboboxSelected>>", self.change_cmap)

        ttk.Separator(self.top_frame, orient='vertical').pack(side=tk.LEFT, fill='y', padx=10)

        self.draw_btn = tk.Button(self.top_frame, text="🎨 Рисование: ВЫКЛ", bg="#ff9800", font=("Arial", 9, "bold"),
                                  width=18, command=self.toggle_drawing_mode)
        self.draw_btn.pack(side=tk.LEFT, padx=5)

        tk.Label(self.top_frame, text="Цвет:", bg="#e0e0e0", font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        self.color_preview = tk.Button(self.top_frame, bg=self.brush_color, width=3, command=self.choose_brush_color)
        self.color_preview.pack(side=tk.LEFT, padx=2)

        tk.Label(self.top_frame, text="Толщина:", bg="#e0e0e0", font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        self.thickness_scale = tk.Scale(self.top_frame, from_=1, to=20, orient=tk.HORIZONTAL, length=100, bg="#e0e0e0",
                                        bd=0, highlightthickness=0)
        self.thickness_scale.set(self.brush_thickness)
        self.thickness_scale.pack(side=tk.LEFT, padx=2)
        self.thickness_scale.bind("<ButtonRelease-1>", self.change_thickness)

        tk.Label(self.top_frame, text="(ЛКМ — рисовать, Ctrl+Z — отмена)", bg="#e0e0e0", fg="#555555",
                 font=("Arial", 8, "italic")).pack(side=tk.RIGHT, padx=10)

        tk.Label(self.left_frame, text="Ось Y", font=("Arial", 10, "bold"), bg="#f0f0f0").pack(anchor="w", pady=5)
        for col in self.all_columns:
            btn = tk.Button(self.left_frame, text=col, width=15, anchor="w", command=lambda c=col: self.set_y(c))
            btn.pack(anchor="w", pady=2, padx=5)
            self.y_buttons[col] = btn

        tk.Label(self.bottom_frame, text="Ось X:", font=("Arial", 10, "bold"), bg="#f0f0f0").grid(row=0, column=0,
                                                                                                  padx=5, sticky="w")
        btn_x_container = tk.Frame(self.bottom_frame, bg="#f0f0f0")
        btn_x_container.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        for i, col in enumerate(self.all_columns):
            row_idx = i // 6
            col_idx = i % 6
            btn = tk.Button(btn_x_container, text=col, width=13, command=lambda c=col: self.set_x(c))
            btn.grid(row=row_idx, column=col_idx, padx=2, pady=2)
            self.x_buttons[col] = btn

        save_btn = tk.Button(self.bottom_frame, text="Сохранить", bg="#4CAF50", fg="white", width=12,
                             font=("Arial", 9, "bold"), command=self.save_chart)
        save_btn.grid(row=0, column=2, padx=20, sticky="e")

    def toggle_drawing_mode(self):
        self.is_drawing_mode = not self.is_drawing_mode
        if self.is_drawing_mode:
            self.draw_btn.configure(text="🎨 Рисование: ВКЛ", bg="#4CAF50", fg="white")
            self.canvas_widget.configure(cursor="pencil")
        else:
            self.draw_btn.configure(text="🎨 Рисование: ВЫКЛ", bg="#ff9800", fg="black")
            self.canvas_widget.configure(cursor="")
            self.is_drawing = False

    def choose_brush_color(self):
        color = colorchooser.askcolor(title="Выберите цвет линии", color=self.brush_color)
        if color[1]:
            self.brush_color = color[1]
            self.color_preview.configure(bg=self.brush_color)

    def change_thickness(self, event):
        self.brush_thickness = self.thickness_scale.get()

    def set_x(self, column):
        self.current_x = column
        self.stop_drawing_mode_on_change()
        self.update_plot()

    def set_y(self, column):
        self.current_y = column
        self.stop_drawing_mode_on_change()
        self.update_plot()

    def change_cmap(self, event):
        self.current_cmap = self.cmap_combo.get()
        self.update_plot()

    def stop_drawing_mode_on_change(self):
        if self.is_drawing_mode:
            self.toggle_drawing_mode()
        self.lines_history.clear()

    def on_press(self, event):
        if not self.is_drawing_mode or event.inaxes != self.ax:
            return
        if event.button == 1:
            self.is_drawing = True
            self.current_line_x = [event.xdata]
            self.current_line_y = [event.ydata]
            self.current_line_object, = self.ax.plot(
                self.current_line_x, self.current_line_y,
                color=self.brush_color, linewidth=self.brush_thickness
            )
            self.canvas.draw()

    def on_move(self, event):
        if not self.is_drawing or event.inaxes != self.ax:
            return
        self.current_line_x.append(event.xdata)
        self.current_line_y.append(event.ydata)
        self.current_line_object.set_data(self.current_line_x, self.current_line_y)
        self.canvas.draw_idle()

    def on_release(self, event):
        if self.is_drawing:
            self.is_drawing = False
            if self.current_line_object:
                self.lines_history.append(self.current_line_object)
                self.current_line_object = None

    def undo_last_line(self, event=None):
        if self.lines_history:
            last_line = self.lines_history.pop()
            last_line.remove()
            self.canvas.draw()

    def update_plot(self):
        self.ax.clear()

        for col, btn in self.x_buttons.items():
            btn.configure(bg="#90EE90" if col == self.current_x else "SystemButtonFace")
        for col, btn in self.y_buttons.items():
            btn.configure(bg="#90EE90" if col == self.current_y else "SystemButtonFace")

        try:
            cmap = plt.get_cmap(self.current_cmap)
        except Exception:
            cmap = plt.get_cmap('viridis')

        rotate_x_labels = False

        if self.current_x == self.current_y and self.current_x in self.numeric_cols:
            data = df[self.current_x].dropna()
            n, bins, patches = self.ax.hist(data, bins=15, edgecolor='black', alpha=0.8)
            for i, patch in enumerate(patches):
                patch.set_facecolor(cmap(i / max(1, len(patches))))
            self.ax.set_title(f"Гистограмма распределения: {self.current_x}", fontsize=11, fontweight='bold')

        elif self.current_x == self.current_y and self.current_x in self.categorical_cols:
            data = df[self.current_x].dropna().value_counts()
            colors = [cmap(i / max(1, len(data))) for i in range(len(data))]
            self.ax.pie(data, labels=data.index, autopct='%1.1f%%', startangle=90, colors=colors,
                        wedgeprops={'edgecolor': 'black'})
            self.ax.set_title(f"Круговая диаграмма: {self.current_x}", fontsize=11, fontweight='bold')

        elif self.current_x in self.categorical_cols and self.current_y in self.numeric_cols:
            grouped = df.groupby(self.current_x)[self.current_y].mean().dropna()
            colors = [cmap(i / max(1, len(grouped))) for i in range(len(grouped))]
            self.ax.bar(grouped.index, grouped.values, color=colors, edgecolor='black')
            self.ax.set_ylabel(f"Среднее от {self.current_y}")
            self.ax.set_title(f"Среднее '{self.current_y}' по категориям '{self.current_x}'", fontsize=11,
                              fontweight='bold')
            rotate_x_labels = True

        elif self.current_x in self.numeric_cols and self.current_y in self.categorical_cols:
            categories = df[self.current_y].dropna().unique()
            data_to_plot = [df[df[self.current_y] == cat][self.current_x].dropna() for cat in categories]
            box = self.ax.boxplot(data_to_plot, vert=False, tick_labels=categories, patch_artist=True)
            for i, patch in enumerate(box['boxes']):
                patch.set_facecolor(cmap(i / max(1, len(categories))))
            self.ax.set_xlabel(self.current_x)
            self.ax.set_title(f"Коробочная диаграмма '{self.current_x}' по категориям '{self.current_y}'", fontsize=11,
                              fontweight='bold')

        else:
            plot_data = df[[self.current_x, self.current_y]].dropna()
            scatter_color = cmap(0.6)
            self.ax.scatter(plot_data[self.current_x], plot_data[self.current_y], marker=MY_MARKER, color=scatter_color,
                            alpha=0.8, edgecolors='black')
            self.ax.set_xlabel(self.current_x)
            self.ax.set_ylabel(self.current_y)
            self.ax.set_title(f"Точечный график: {self.current_y} от {self.current_x}", fontsize=11, fontweight='bold')
            self.ax.grid(True, linestyle='--', alpha=0.5)
            if self.current_x in self.categorical_cols:
                rotate_x_labels = True

        if rotate_x_labels:
            plt.setp(self.ax.get_xticklabels(), rotation=30, ha='right', fontsize=9)
            self.fig.subplots_adjust(left=0.12, right=0.95, top=0.90, bottom=0.25)
        else:
            self.fig.subplots_adjust(left=0.12, right=0.95, top=0.90, bottom=0.15)

        self.canvas.draw()

    def save_chart(self):
        now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"draw_{now}.png"
        try:
            self.fig.savefig(filename, dpi=300, bbox_inches='tight')
            messagebox.showinfo("Успех", f"График с рисунками сохранен как:\n{filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")


if __name__ == '__main__':
    root = tk.Tk()
    app = DrawApp(root)
    root.mainloop()