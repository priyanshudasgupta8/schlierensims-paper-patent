import tkinter as tk
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import matplotlib.cm as cm
import serial

port = '/dev/cu.usbmodem1201'
ard = serial.Serial(port, 9600)

# Global variables
MAX_FRAMES = 100  # Default value, will be set by the user
frames = []
current_frame_index = 0
adjustments_made = False

class DraggableLine:
    def __init__(self, ax, x_vals, y_vals, draggable_x, draggable_y):
        self.ax = ax
        self.x_vals = x_vals
        self.y_vals = y_vals
        self.draggable_x = draggable_x
        self.draggable_y = draggable_y
        self.line, = ax.plot(x_vals, y_vals, marker='o')
        self.draggable_point_index = None
        self.press = None

        self.cidpress = self.line.figure.canvas.mpl_connect('button_press_event', self.on_press)
        self.cidrelease = self.line.figure.canvas.mpl_connect('button_release_event', self.on_release)
        self.cidmotion = self.line.figure.canvas.mpl_connect('motion_notify_event', self.on_motion)

    def on_press(self, event):
        if event.inaxes != self.line.axes: return
        contains, _ = self.line.contains(event)
        if not contains: return

        self.press = event.xdata, event.ydata
        distances = np.hypot(self.x_vals - event.xdata, self.y_vals - event.ydata)
        self.draggable_point_index = np.argmin(distances)

    def on_motion(self, event):
        if self.press is None or self.draggable_point_index is None: return
        if event.inaxes != self.line.axes: return

        if self.draggable_x:
            self.x_vals[self.draggable_point_index] = event.xdata
        if self.draggable_y:
            self.y_vals[self.draggable_point_index] = event.ydata

        self.line.set_xdata(self.x_vals)
        self.line.set_ydata(self.y_vals)
        self.line.figure.canvas.draw()
        update_grid()
        global adjustments_made
        adjustments_made = True
        preset_var.set("Custom")

    def on_release(self, event):
        self.press = None
        self.draggable_point_index = None
        self.line.figure.canvas.draw()
        update_grid()

    def disconnect(self):
        self.line.figure.canvas.mpl_disconnect(self.cidpress)
        self.line.figure.canvas.mpl_disconnect(self.cidrelease)
        self.line.figure.canvas.mpl_disconnect(self.cidmotion)

def update_grid():
    top_view_y_vals = draggable_line_top.y_vals
    side_view_x_vals = draggable_line_side.x_vals

    try:
        min_speed = float(min_speed_entry.get())
        max_speed = float(max_speed_entry.get())
    except ValueError:
        min_speed = 0
        max_speed = 255

    min_value = 0
    max_value = 1000000

    for i in range(10):
        for j in range(10):
            if (i == 0 or i == 9) and (j < 1 or j > 8):
                continue
            row = side_view_x_vals[i]
            col = top_view_y_vals[j]
            value = row * col

            normalized_value = (value - min_value) / (max_value - min_value) * (max_speed - min_speed) + min_speed
            normalized_value = np.clip(normalized_value, min_speed, max_speed)

            color = cm.RdYlBu_r((normalized_value - min_speed) / (max_speed - min_speed))
            color_hex = '#%02x%02x%02x' % (int(color[0] * 255), int(color[1] * 255), int(color[2] * 255))

            if grid_labels[i][j].cget('text') != 'DIS':
                grid_labels[i][j].config(bg=color_hex, text=f'{int(normalized_value):02d}', fg='black')

def apply_preset(preset):
    x_vals_top = np.linspace(1, 10, 10)
    y_vals_side = np.linspace(1, 10, 10)

    if preset == "All Off":
        y_vals_top = np.full(10, 0)
        x_vals_side = np.full(10, 0)
    elif preset == "All On":
        y_vals_top = np.full(10, 1000)
        x_vals_side = np.full(10, 1000)
    elif preset == "Gaussian Cone":
        y_vals_top = np.array([200, 400, 600, 800, 1000, 1000, 800, 600, 400, 200])
        x_vals_side = np.array([200, 400, 600, 800, 1000, 1000, 800, 600, 400, 200])
    elif preset == "Inverse Gaussian Cone":
        y_vals_top = np.array([1000,1000,750,500,250,250,500,750,1000,1000])
        x_vals_side = np.array([1000,1000,750,500,250,250,500,750,1000,1000])
    elif preset == "Double Gaussian Cone":
        y_vals_top = np.array([600,1000,1000,600,400,400,600,1000,1000,600])
        x_vals_side = np.array([200,400,600,800,1000,1000,800,600,400,200])
    elif preset == "Quadruple Gaussian Cone":
        y_vals_top = np.array([200, 600, 1000, 800, 400, 400, 800, 1000, 600, 200])
        x_vals_side = np.array([200, 600, 1000, 800, 400, 400, 800, 1000, 600, 200])
    elif preset == "Checkerboard":
        y_vals_top = np.array([1000,0,1000,0,1000,0,1000,0,1000,0])
        x_vals_side = np.array([1000,0,1000,0,1000,0,1000,0,1000,0])
   
    draggable_line_top.x_vals = x_vals_top
    draggable_line_top.y_vals = y_vals_top
    draggable_line_top.line.set_xdata(x_vals_top)
    draggable_line_top.line.set_ydata(y_vals_top)
    draggable_line_top.ax.relim()
    draggable_line_top.ax.autoscale_view()
    draggable_line_top.line.figure.canvas.draw()

    draggable_line_side.x_vals = x_vals_side
    draggable_line_side.y_vals = y_vals_side
    draggable_line_side.line.set_xdata(x_vals_side)
    draggable_line_side.line.set_ydata(y_vals_side)
    draggable_line_side.ax.relim()
    draggable_line_side.ax.autoscale_view()
    draggable_line_side.line.figure.canvas.draw()

    update_grid()

def on_send():
    def send_frame(frame_index):
        if frame_index >= len(frames):
            return

        frame = frames[frame_index]
        data_to_send = "<"  # Start marker
        box_number = 1
        for i in range(10):
            for j in range(10):
                if (i == 0 or i == 9) and (j < 1 or j > 8):
                    continue
                speed = frame['fan_speeds'][i][j]
                data_to_send += f'{box_number},{speed};'  # Use ';' as a delimiter
                box_number += 1
        data_to_send += ">"  # End marker

        print(f"Sending data for frame {frame_index + 1}:\n{data_to_send}")
        ard.write(data_to_send.encode())  # Send data to the Arduino

        duration = frame['duration']
        root.after(duration * 1000, lambda: send_frame(frame_index + 1))

    send_frame(0)


def reset_all():
    global adjustments_made
    # Reset the TOP VIEW graph
    draggable_line_top.x_vals = np.linspace(1, 10, 10)
    draggable_line_top.y_vals = np.full(10, 0)  # Initialize y_vals to 500
    draggable_line_top.line.set_xdata(draggable_line_top.x_vals)
    draggable_line_top.line.set_ydata(draggable_line_top.y_vals)
    draggable_line_top.ax.relim()
    draggable_line_top.ax.autoscale_view()
    draggable_line_top.line.figure.canvas.draw()

    # Reset the SIDE VIEW graph
    draggable_line_side.x_vals = np.full(10, 0)  # Initialize x_vals to 500
    draggable_line_side.y_vals = np.linspace(1, 10, 10)
    draggable_line_side.line.set_xdata(draggable_line_side.x_vals)
    draggable_line_side.line.set_ydata(draggable_line_side.y_vals)
    draggable_line_side.ax.relim()
    draggable_line_side.ax.autoscale_view()
    draggable_line_side.line.figure.canvas.draw()

    # Reset the grid labels
    for i in range(10):
        for j in range(10):
            if (i == 0 or i == 9) and (j < 1 or j > 8):
                continue
            grid_labels[i][j].config(bg='#ffffff', text='0', fg='black')

    min_speed_entry.delete(0, tk.END)
    min_speed_entry.insert(0, "0")
    max_speed_entry.delete(0, tk.END)
    max_speed_entry.insert(0, "255")

    adjustments_made = False
    preset_var.set("All Off")

def on_frame_select(event):
    global current_frame_index
    selected_frame = frame_combobox.get()
    if selected_frame:
        frame_number = int(selected_frame.split()[1])
        current_frame_index = frame_number - 1
        load_frame(current_frame_index)

def save_frame():
    frame = frames[current_frame_index]
    for i in range(10):
        for j in range(10):
            if (i == 0 or i == 9) and (j < 1 or j > 8):
                continue
            frame['fan_speeds'][i][j] = int(grid_labels[i][j].cget('text'))
    frame['duration'] = int(frame_duration_entry.get())

def load_frame(frame_index):
    frame = frames[frame_index]
    for i in range(10):
        for j in range(10):
            if (i == 0 or i == 9) and (j < 1 or j > 8):
                continue
            speed = frame['fan_speeds'][i][j]
            color = cm.RdYlBu_r((speed - 0) / (255 - 0))
            color_hex = '#%02x%02x%02x' % (int(color[0] * 255), int(color[1] * 255), int(color[2] * 255))
            grid_labels[i][j].config(bg=color_hex, text=f'{speed:02d}', fg='black')
    frame_duration_entry.delete(0, tk.END)
    frame_duration_entry.insert(0, str(frame['duration']))

def edit_fan_speed(event, i, j):
    if grid_labels[i][j].cget('text') == 'DIS':
        return
    new_speed = tk.simpledialog.askinteger("Input", f"Enter speed for fan ({i+1},{j+1})", minvalue=0, maxvalue=255)
    if new_speed is not None:
        update_single_fan(i, j, new_speed)

def update_single_fan(i, j, speed):
    color = cm.RdYlBu_r((speed - 0) / (255 - 0))
    color_hex = '#%02x%02x%02x' % (int(color[0] * 255), int(color[1] * 255), int(color[2] * 255))
    grid_labels[i][j].config(bg=color_hex, text=f'{speed:02d}', fg='black')

def ask_for_max_frames():
    global MAX_FRAMES, frames
    root = tk.Tk()
    root.withdraw()  # Hide the root window
    MAX_FRAMES = tk.simpledialog.askinteger("Input", "Enter the number of frames:", minvalue=1, maxvalue=1000)
    root.destroy()  # Destroy the root window after getting input
    frames = [{'fan_speeds': [[0 for _ in range(10)] for _ in range(10)], 'duration': 0} for _ in range(MAX_FRAMES)]

# Start of the main program
ask_for_max_frames()  # Ask the user for the number of frames

root = tk.Tk()
root.title("Fan Array Control Panel")
root.geometry("1200x800")

# Create frames for top and side view
frame_top_view = tk.Frame(root)
frame_top_view.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
frame_side_view = tk.Frame(root)
frame_side_view.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# Top view plot
fig_top = Figure(figsize=(5, 2.5), dpi=100)
ax_top = fig_top.add_subplot(111)
ax_top.set_title("Top View (Looking Down at the Grid)")
ax_top.set_xlim(1, 10)
ax_top.set_ylim(0, 1000)
draggable_line_top = DraggableLine(ax_top, np.linspace(1, 10, 10), np.full(10, 0), draggable_x=False, draggable_y=True)

canvas_top = FigureCanvasTkAgg(fig_top, master=frame_top_view)
canvas_top.draw()
canvas_top.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

# Side view plot
fig_side = Figure(figsize=(5, 2.5), dpi=100)
ax_side = fig_side.add_subplot(111)
ax_side.set_title("Side View (Looking at the Grid from the Side)")
ax_side.set_xlim(0, 1000)
ax_side.set_ylim(10, 1)
draggable_line_side = DraggableLine(ax_side, np.full(10, 0), np.linspace(1, 10, 10), draggable_x=True, draggable_y=False)

canvas_side = FigureCanvasTkAgg(fig_side, master=frame_side_view)
canvas_side.draw()
canvas_side.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

# Speed range entry
speed_frame = tk.Frame(root)
speed_frame.pack(side=tk.TOP, pady=10)

tk.Label(speed_frame, text="Min Speed:").pack(side=tk.LEFT)
min_speed_entry = tk.Entry(speed_frame, width=5)
min_speed_entry.insert(0, "0")
min_speed_entry.pack(side=tk.LEFT, padx=5)

tk.Label(speed_frame, text="Max Speed:").pack(side=tk.LEFT)
max_speed_entry = tk.Entry(speed_frame, width=5)
max_speed_entry.insert(0, "255")
max_speed_entry.pack(side=tk.LEFT, padx=5)

# Preset dropdown
preset_var = tk.StringVar()
preset_var.set("All Off")
preset_dropdown = ttk.Combobox(root, textvariable=preset_var, values=["All Off", "All On", "Gaussian Cone", "Inverse Gaussian Cone", "Double Gaussian Cone", "Quadruple Gaussian Cone", "Checkerboard"], state="readonly")
preset_dropdown.pack(side=tk.TOP, pady=10)
preset_dropdown.bind("<<ComboboxSelected>>", lambda e: apply_preset(preset_var.get()))

# Control buttons
control_frame = tk.Frame(root)
control_frame.pack(side=tk.TOP, pady=10)

reset_button = tk.Button(control_frame, text="Reset All", command=reset_all)
reset_button.pack(side=tk.LEFT, padx=5)

send_button = tk.Button(control_frame, text="Send", command=on_send)
send_button.pack(side=tk.LEFT, padx=5)

# Frame selection and duration
frame_control_frame = tk.Frame(root)
frame_control_frame.pack(side=tk.TOP, pady=10)

frame_label = tk.Label(frame_control_frame, text="Select Frame:")
frame_label.pack(side=tk.LEFT, padx=5)

frame_combobox = ttk.Combobox(frame_control_frame, values=[f"Frame {i + 1}" for i in range(MAX_FRAMES)], state="readonly")
frame_combobox.pack(side=tk.LEFT, padx=5)
frame_combobox.bind("<<ComboboxSelected>>", on_frame_select)

duration_label = tk.Label(frame_control_frame, text="Duration (s):")
duration_label.pack(side=tk.LEFT, padx=5)

frame_duration_entry = tk.Entry(frame_control_frame, width=5)
frame_duration_entry.insert(0, "0")
frame_duration_entry.pack(side=tk.LEFT, padx=5)

save_frame_button = tk.Button(frame_control_frame, text="Save Frame", command=save_frame)
save_frame_button.pack(side=tk.LEFT, padx=5)

# Grid for fan speeds
grid_frame = tk.Frame(root)
grid_frame.pack(side=tk.TOP, pady=10)

grid_labels = [[None for _ in range(10)] for _ in range(10)]

for i in range(10):
    for j in range(10):
        if (i == 0 or i == 9) and (j < 1 or j > 8):
            label = tk.Label(grid_frame, text="DIS", bg="#cccccc", width=5, height=2, relief=tk.RAISED)
        else:
            label = tk.Label(grid_frame, text="0", bg="#ffffff", width=5, height=2, relief=tk.RAISED)
            label.bind("<Button-1>", lambda event, i=i, j=j: edit_fan_speed(event, i, j))
        label.grid(row=i, column=j, padx=2, pady=2)
        grid_labels[i][j] = label

# Initial grid update
update_grid()

root.mainloop()
