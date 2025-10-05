# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import colorchooser, ttk, simpledialog, messagebox
import math

class DrawingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Редактор чертежей")
        
        self.pixel_to_mm = 0.264583
        
        self.current_tool = "line"
        self.current_color = "black"
        self.line_width = 2
        self.start_x = None
        self.start_y = None
        self.temp_object = None
        self.circle_center = None
        self.line_start_point = None
        
        self.grid_size_mm = 10
        self.grid_size = int(self.grid_size_mm / self.pixel_to_mm)
        self.grid_lines = []
        self.show_grid = tk.BooleanVar(value=False)
        
        self.snap_to_grid = tk.BooleanVar(value=False)
        self.snap_to_points = tk.BooleanVar(value=False)
        self.end_points = []
        
        self.dim_points = []
        self.dim_type = tk.StringVar(value="linear")
        self.precision = tk.IntVar(value=1)
        self.rounding_step = tk.DoubleVar(value=0.1)
        
        self.history = []
        
        self.text_color = "black"
        self.font_family = tk.StringVar(value="Arial")
        self.font_size = tk.IntVar(value=12)
        self.font_weight = tk.StringVar(value="normal")
        self.font_slant = tk.StringVar(value="roman")
        
        self.create_widgets()
        
    def create_widgets(self):
        tool_frame = tk.Frame(self.root)
        tool_frame.pack(side=tk.LEFT, fill=tk.Y, padx=2, pady=2)
        
        tools = [
            ("Линия", "line"),
            ("Прямоугольник", "rectangle"),
            ("Круг", "circle"),
            ("Размер", "dimension"),
            ("Текст", "text")
        ]
        
        for text, tool in tools:
            btn = tk.Button(tool_frame, text=text, command=lambda t=tool: self.set_tool(t))
            btn.pack(pady=2, fill=tk.X)
            
        erase_btn = tk.Button(tool_frame, text="Стереть", command=lambda: self.set_tool("erase"))
        erase_btn.pack(pady=2, fill=tk.X)
            
        color_btn = tk.Button(tool_frame, text="Цвет", command=self.choose_color)
        color_btn.pack(pady=5, fill=tk.X)
        
        self.width_entry = tk.Entry(tool_frame)
        self.width_entry.insert(0, "2")
        self.width_entry.pack(pady=5)
        set_width_btn = tk.Button(tool_frame, text="Толщина", command=self.set_width)
        set_width_btn.pack(pady=2, fill=tk.X)
        
        style_label = tk.Label(tool_frame, text="Стиль линии:")
        style_label.pack(pady=2)
        self.line_style_var = tk.StringVar(value="solid")
        style_menu = ttk.Combobox(tool_frame, textvariable=self.line_style_var, 
                                 values=["solid", "dash", "dot", "dash-dot"])
        style_menu.pack(pady=2)
        
        arrow_label = tk.Label(tool_frame, text="Стрелка:")
        arrow_label.pack(pady=2)
        self.arrow_style_var = tk.StringVar(value="none")
        arrow_menu = ttk.Combobox(tool_frame, textvariable=self.arrow_style_var,
                                 values=["none", "first", "last", "both"])
        arrow_menu.pack(pady=2)
        
        # Настройки размеров
        dim_settings_frame = tk.LabelFrame(tool_frame, text="Настройки размеров")
        dim_settings_frame.pack(pady=5, fill=tk.X)
        
        dim_type_label = tk.Label(dim_settings_frame, text="Тип размера:")
        dim_type_label.pack(pady=2)
        self.dim_type_menu = ttk.Combobox(dim_settings_frame, textvariable=self.dim_type,
                                        values=["linear", "diameter", "radius"])
        self.dim_type_menu.pack(pady=2)
        
        precision_label = tk.Label(dim_settings_frame, text="Точность (знаков):")
        precision_label.pack(pady=2)
        self.precision_spin = tk.Spinbox(dim_settings_frame, from_=0, to=3, 
                                       textvariable=self.precision, width=5)
        self.precision_spin.pack(pady=2)
        
        rounding_label = tk.Label(dim_settings_frame, text="Шаг округления (мм):")
        rounding_label.pack(pady=2)
        self.rounding_step_entry = tk.Entry(dim_settings_frame)
        self.rounding_step_entry.insert(0, "0.1")
        self.rounding_step_entry.pack(pady=2)
        
        update_dim_btn = tk.Button(dim_settings_frame, text="Применить настройки", command=self.update_dim_settings)
        update_dim_btn.pack(pady=2)
        
        # Настройки шрифта
        font_frame = tk.LabelFrame(tool_frame, text="Шрифт")
        font_frame.pack(pady=5, fill=tk.X)
        
        self.font_family = tk.StringVar(value="Arial")
        font_family_menu = ttk.Combobox(font_frame, textvariable=self.font_family,
                                      values=["Arial", "Times New Roman", "Courier", "Verdana"])
        font_family_menu.pack(pady=2)
        
        self.font_size = tk.IntVar(value=12)
        font_size_spin = tk.Spinbox(font_frame, from_=8, to=36, textvariable=self.font_size)
        font_size_spin.pack(pady=2)
        
        font_style_frame = tk.Frame(font_frame)
        font_style_frame.pack(pady=2)
        tk.Checkbutton(font_style_frame, text="Жирный", variable=self.font_weight,
                      onvalue="bold", offvalue="normal").pack(side=tk.LEFT)
        tk.Checkbutton(font_style_frame, text="Курсив", variable=self.font_slant,
                      onvalue="italic", offvalue="roman").pack(side=tk.LEFT)
        
        text_color_btn = tk.Button(font_frame, text="Цвет текста", command=self.choose_text_color)
        text_color_btn.pack(pady=2)
        
        # Настройки сетки
        grid_frame = tk.LabelFrame(tool_frame, text="Сетка")
        grid_frame.pack(pady=5, fill=tk.X)
        
        tk.Checkbutton(grid_frame, text="Показать", variable=self.show_grid, 
                      command=self.toggle_grid).pack(anchor=tk.W)
        tk.Checkbutton(grid_frame, text="Привязка к сетке", variable=self.snap_to_grid).pack(anchor=tk.W)
        
        self.grid_size_entry = tk.Entry(grid_frame)
        self.grid_size_entry.insert(0, "10")
        self.grid_size_entry.pack(pady=2)
        tk.Button(grid_frame, text="Размер сетки", command=self.update_grid).pack(fill=tk.X)
        
        tk.Checkbutton(tool_frame, text="Привязка к точкам", variable=self.snap_to_points).pack(anchor=tk.W)
        
        # Управление
        clear_btn = tk.Button(tool_frame, text="Очистить", command=self.clear_canvas)
        clear_btn.pack(pady=5, fill=tk.X)
        
        undo_btn = tk.Button(tool_frame, text="Отменить", command=self.undo)
        undo_btn.pack(pady=5, fill=tk.X)
        
        # Холст
        self.canvas = tk.Canvas(self.root, width=800, height=600, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", self.on_canvas_resize)
        
        self.canvas.bind("<Button-1>", self.start_drawing)
        self.canvas.bind("<B1-Motion>", self.draw_preview)
        self.canvas.bind("<ButtonRelease-1>", self.finish_drawing)

        self.toggle_grid()

    def update_dim_settings(self):
        try:
            rounding_step = float(self.rounding_step_entry.get())
            if rounding_step <= 0:
                raise ValueError("Шаг округления должен быть больше 0")
            self.rounding_step.set(rounding_step)
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            self.rounding_step_entry.delete(0, tk.END)
            self.rounding_step_entry.insert(0, "0.1")
            self.rounding_step.set(0.1)

    def set_tool(self, tool):
        self.current_tool = tool
        self.dim_points = []
        self.circle_center = None
        self.line_start_point = None
        self.canvas.unbind("<Motion>")
        if self.temp_object:
            self.canvas.delete(self.temp_object)
            self.temp_object = None

    def choose_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.current_color = color

    def choose_text_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.text_color = color

    def set_width(self):
        try:
            self.line_width = int(self.width_entry.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Введите целое число для толщины линии")

    def clear_canvas(self):
        self.canvas.delete("all")
        self.end_points.clear()
        self.history.clear()

    def start_drawing(self, event):
        x, y = self.apply_snapping(event.x, event.y)
        
        if self.current_tool == "erase":
            items = self.canvas.find_overlapping(x-2, y-2, x+2, y+2)
            if items:
                self.canvas.delete(items[0])
            return
        
        if self.current_tool == "text":
            text = simpledialog.askstring("Текст", "Введите текст:")
            if text:
                font_config = (
                    self.font_family.get(),
                    self.font_size.get(),
                    f"{self.font_weight.get()} {self.font_slant.get()}".strip()
                )
                text_id = self.canvas.create_text(
                    x, y,
                    text=text,
                    fill=self.text_color,
                    font=font_config,
                    anchor="nw"
                )
                self.history.append(text_id)
            return
        
        if self.current_tool == "circle":
            if self.circle_center is None:
                self.circle_center = (x, y)
                self.canvas.bind("<Motion>", self.update_circle_preview)
            else:
                radius = math.hypot(x - self.circle_center[0], y - self.circle_center[1])
                self.history.append(
                    self.canvas.create_oval(
                        self.circle_center[0]-radius,
                        self.circle_center[1]-radius,
                        self.circle_center[0]+radius,
                        self.circle_center[1]+radius,
                        outline=self.current_color,
                        width=self.line_width,
                        dash=self.get_dash_pattern()
                    )
                )
                self.end_points.extend([self.circle_center, (x, y)])
                self.circle_center = None
                self.canvas.unbind("<Motion>")
                if self.temp_object:
                    self.canvas.delete(self.temp_object)
                    self.temp_object = None
            return
        
        if self.current_tool == "line":
            if self.line_start_point is None:
                self.line_start_point = (x, y)
                self.canvas.bind("<Motion>", self.update_line_preview)
            else:
                line_id = self.canvas.create_line(
                    self.line_start_point[0], self.line_start_point[1], x, y,
                    fill=self.current_color, width=self.line_width,
                    dash=self.get_dash_pattern(),
                    arrow=self.arrow_style_var.get()
                )
                self.history.append(line_id)
                self.end_points.extend([self.line_start_point, (x, y)])
                self.line_start_point = None
                self.canvas.unbind("<Motion>")
                if self.temp_object:
                    self.canvas.delete(self.temp_object)
                    self.temp_object = None
            return
        
        if self.current_tool == "dimension":
            if len(self.dim_points) < 3:
                self.dim_points.append((x, y))
                if len(self.dim_points) == 3:
                    self.draw_dimension()
                    self.dim_points = []
            return

        self.start_x = x
        self.start_y = y

    def draw_preview(self, event):
        if self.current_tool in ["erase", "text", "circle", "line", "dimension"]:
            return
            
        x, y = self.apply_snapping(event.x, event.y)
        
        if self.temp_object:
            self.canvas.delete(self.temp_object)
            
        if self.current_tool == "rectangle":
            self.temp_object = self.canvas.create_rectangle(
                self.start_x, self.start_y, x, y,
                outline=self.current_color, width=self.line_width,
                dash=self.get_dash_pattern()
            )

    def finish_drawing(self, event):
        if self.current_tool == "rectangle" and self.temp_object:
            coords = self.canvas.coords(self.temp_object)
            self.end_points.extend([(coords[0], coords[1]), (coords[2], coords[1]),
                                   (coords[0], coords[3]), (coords[2], coords[3])])
            self.history.append(self.temp_object)
            self.temp_object = None

    def draw_dimension(self):
        if len(self.dim_points) != 3:
            return

        start, end, pos = self.dim_points
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        distance_px = math.hypot(dx, dy)
        distance_mm = distance_px * self.pixel_to_mm
        
        # Применение округления
        step = self.rounding_step.get()
        rounded_distance = round(distance_mm / step) * step

        precision = self.precision.get()
        format_str = f"{{:.{precision}f}}"
        text = format_str.format(rounded_distance)

        if self.dim_type.get() == "diameter":
            text = "Ø" + text
        elif self.dim_type.get() == "radius":
            text = f"R{text}"

        text_id = self.canvas.create_text(
            pos[0], pos[1],
            text=text,
            fill=self.current_color,
            font=(self.font_family.get(), self.font_size.get()),
            anchor="center"
        )

        self.history.append(text_id)

    def update_line_preview(self, event):
        if self.line_start_point:
            x, y = self.apply_snapping(event.x, event.y)
            if self.temp_object:
                self.canvas.delete(self.temp_object)
            self.temp_object = self.canvas.create_line(
                self.line_start_point[0], self.line_start_point[1], x, y,
                fill=self.current_color, width=self.line_width,
                dash=self.get_dash_pattern(),
                arrow=self.arrow_style_var.get()
            )

    def update_circle_preview(self, event):
        if self.circle_center:
            x, y = self.apply_snapping(event.x, event.y)
            radius = math.hypot(x - self.circle_center[0], y - self.circle_center[1])
            if self.temp_object:
                self.canvas.delete(self.temp_object)
            self.temp_object = self.canvas.create_oval(
                self.circle_center[0]-radius,
                self.circle_center[1]-radius,
                self.circle_center[0]+radius,
                self.circle_center[1]+radius,
                outline=self.current_color,
                width=self.line_width,
                dash=self.get_dash_pattern()
            )

    def snap_to_grid_coords(self, x, y):
        grid = self.grid_size
        return round(x / grid) * grid, round(y / grid) * grid
        
    def snap_to_nearest_point(self, x, y, threshold=10):
        min_dist = threshold**2
        result = None
        
        for point in self.end_points:
            dx = point[0] - x
            dy = point[1] - y
            dist = dx*dx + dy*dy
            if dist < min_dist:
                min_dist = dist
                result = point
                
        return result if result else (x, y)
        
    def apply_snapping(self, x, y):
        if self.snap_to_grid.get():
            x, y = self.snap_to_grid_coords(x, y)
        if self.snap_to_points.get():
            x, y = self.snap_to_nearest_point(x, y)
        return x, y
        
    def get_dash_pattern(self):
        return {
            "solid": None,
            "dash": (6, 4),
            "dot": (2, 4),
            "dash-dot": (6, 4, 2, 4)
        }.get(self.line_style_var.get(), None)

    def toggle_grid(self):
        if self.show_grid.get():
            self.draw_grid()
        else:
            self.delete_grid()
            
    def draw_grid(self):
        self.delete_grid()
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        for x in range(0, width, self.grid_size):
            self.grid_lines.append(
                self.canvas.create_line(x, 0, x, height, fill="lightgray", tags="grid")
            )
        for y in range(0, height, self.grid_size):
            self.grid_lines.append(
                self.canvas.create_line(0, y, width, y, fill="lightgray", tags="grid")
            )
        self.canvas.tag_lower("grid")
        
    def delete_grid(self):
        for line in self.grid_lines:
            self.canvas.delete(line)
        self.grid_lines.clear()
        
    def update_grid(self):
        try:
            self.grid_size_mm = int(self.grid_size_entry.get())
            self.grid_size = int(self.grid_size_mm / self.pixel_to_mm)
            if self.show_grid.get():
                self.draw_grid()
        except ValueError:
            messagebox.showerror("Ошибка", "Введите целое число для размера сетки")
            
    def on_canvas_resize(self, event):
        if self.show_grid.get():
            self.draw_grid()

    def undo(self):
        if self.history:
            last_item = self.history.pop()
            self.canvas.delete(last_item)

if __name__ == "__main__":
    root = tk.Tk()
    app = DrawingApp(root)
    root.mainloop()