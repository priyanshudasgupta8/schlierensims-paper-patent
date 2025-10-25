import tkinter as tk
from tkinter import ttk, messagebox
from camera_utils import process_video

def main():
    root = tk.Tk()
    root.title("Video Processing")

    global recording, out, start_time
    recording = False
    out = None
    start_time = None

    global width, height, fps_slider, playback_speed_slider, frame_type_var, sensitivity_var, filter_var, kalman_enabled

    width = tk.StringVar(value="3000")
    height = tk.StringVar(value="1500")

    tk.Label(root, text="Width:").grid(row=1, column=0, padx=5, pady=5)
    tk.Entry(root, textvariable=width).grid(row=1, column=1, padx=5, pady=5)

    tk.Label(root, text="Height:").grid(row=2, column=0, padx=5, pady=5)
    tk.Entry(root, textvariable=height).grid(row=2, column=1, padx=5, pady=5)

    tk.Label(root, text="Target FPS:").grid(row=3, column=0, padx=5, pady=5)
    fps_slider = tk.Scale(root, from_=1, to_=240, orient=tk.HORIZONTAL)
    fps_slider.set(120)
    fps_slider.grid(row=3, column=1, padx=5, pady=5)

    tk.Label(root, text="Playback Speed:").grid(row=4, column=0, padx=5, pady=5)
    playback_speed_slider = tk.Scale(root, from_=0.1, to_=3.0, orient=tk.HORIZONTAL, resolution=0.1)
    playback_speed_slider.set(1.0)
    playback_speed_slider.grid(row=4, column=1, padx=5, pady=5)

    tk.Label(root, text="Frame Type:").grid(row=5, column=0, padx=5, pady=5)
    frame_type_var = tk.StringVar(value="Difference")
    frame_type_menu = ttk.Combobox(root, textvariable=frame_type_var)
    frame_type_menu['values'] = ("Difference", "Threshold", "Colormap", "Filtered")
    frame_type_menu.grid(row=5, column=1, padx=5, pady=5)

    tk.Label(root, text="Sensitivity:").grid(row=6, column=0, padx=5, pady=5)
    sensitivity_var = tk.StringVar(value="Normal Sensitivity")
    sensitivity_menu = ttk.Combobox(root, textvariable=sensitivity_var)
    sensitivity_menu['values'] = ("Normal Sensitivity", "High Sensitivity")
    sensitivity_menu.grid(row=6, column=1, padx=5, pady=5)

    tk.Label(root, text="Filter Type:").grid(row=7, column=0, padx=5, pady=5)
    filter_var = tk.StringVar(value="None")
    filter_menu = ttk.Combobox(root, textvariable=filter_var)
    filter_menu['values'] = ("None", "Gaussian Blur", "Median Blur", "Bilateral Filter", "Histogram Equalization")
    filter_menu.grid(row=7, column=1, padx=5, pady=5)

    kalman_enabled = tk.BooleanVar(value=False)
    tk.Checkbutton(root, text="Enable Kalman Filter", variable=kalman_enabled).grid(row=8, column=0, columnspan=2, pady=10)

    def start_video():
        process_video(width.get(), height.get(), fps_slider.get(), playback_speed_slider.get(), frame_type_var.get(), sensitivity_var.get(), filter_var.get(), kalman_enabled.get())

    tk.Button(root, text="Start Live Feed", command=start_video).grid(row=10, column=0, columnspan=3, pady=10)

    root.mainloop()

if __name__ == "__main__":
    main()
