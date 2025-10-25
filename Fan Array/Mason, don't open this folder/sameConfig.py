import tkinter as tk
from tkinter import colorchooser

class FanControlApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Fan Control")
        self.buttons = {}
        self.fan_speeds = {}
        self.setup_ui()

    def setup_ui(self):
        self.speed_label = tk.Label(self.root, text="Enter Speed (0-100):")
        self.speed_label.grid(row=0, column=0, padx=10, pady=10)
        self.speed_entry = tk.Entry(self.root)
        self.speed_entry.grid(row=0, column=1, padx=10, pady=10)    
        self.apply_button = tk.Button(self.root, text="Apply Speed", command=self.apply_speed)
        self.apply_button.grid(row=0, column=2, padx=10, pady=10)
        self.create_fan_buttons()

    def create_fan_buttons(self):
        num_fans = 96
        for i in range(1, num_fans + 1):
            row = (i - 1) // 8 + 1
            col = (i - 1) % 8
            
            button = tk.Button(self.root, text=f"Fan {i}", command=lambda i=i: self.select_fan(i))
            button.grid(row=row, column=col, padx=5, pady=5, sticky='ew')
            
            self.buttons[i] = button
            self.fan_speeds[i] = 0 
        
    def select_fan(self, fan_id):
        self.current_fan = fan_id
        self.update_fan_speed_display()
        
    def update_fan_speed_display(self):
        if hasattr(self, 'current_fan'):
            selected_fan = self.current_fan
            speed = self.fan_speeds.get(selected_fan, 0)
            self.speed_entry.delete(0, tk.END)
            self.speed_entry.insert(0, str(speed))

    def apply_speed(self):
        if hasattr(self, 'current_fan'):
            try:
                speed = int(self.speed_entry.get())
                if 0 <= speed <= 100:
                    self.fan_speeds[self.current_fan] = speed
                    self.update_button_color(self.current_fan, speed)
                else:
                    tk.messagebox.showerror("Invalid Speed", "Speed must be between 0 and 100.")
            except ValueError:
                tk.messagebox.showerror("Invalid Input", "Please enter a valid integer.")

    def update_button_color(self, fan_id, speed):
        if speed > 80:
            color = "#FF00FF" 
        elif speed > 60:
            color = "#FF0000" 
        elif speed > 40:
            color = "#FFFF00"
        elif speed > 20:
            color = "#00FF00"
        else:
            color = "#0000FF"
        self.buttons[fan_id].config(bg=color)

if __name__ == "__main__":
    root = tk.Tk()
    app = FanControlApp(root)
    root.mainloop()
