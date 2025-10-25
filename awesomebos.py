import cv2
import numpy as np
from scipy.fft import fft2, ifft2, fftshift
from scipy.ndimage import gaussian_filter
from scipy.signal import cwt, ricker
from pywt import wavedec2, waverec2
from matplotlib.colors import Normalize
import matplotlib.pyplot as plt
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import filedialog
from tkinter import messagebox
import threading
import queue
import os
from datetime import datetime

colormap_mode = "color"
paused = False
current_frame = None

# Kalman Filter Class
class KalmanFilter:
    def __init__(self):
        self.kalman = cv2.KalmanFilter(4, 2)
        self.kalman.measurementMatrix = np.array([[1, 0, 0, 0],
                                                  [0, 1, 0, 0]], np.float32)
        self.kalman.transitionMatrix = np.array([[1, 0, 1, 0],
                                                 [0, 1, 0, 1],
                                                 [0, 0, 1, 0],
                                                 [0, 0, 0, 1]], np.float32)
        self.kalman.processNoiseCov = np.eye(4, dtype=np.float32) * 0.03
        
        # Define the spatial smoothing matrix and regularization parameter
        self.spatial_smoothing_matrix = np.array([[0, 0, 0, 0],
                                                  [0, 0, 0, 0],
                                                  [0, 0, 1, 0],
                                                  [0, 0, 0, 1]], np.float32)
        self.lambda_param = 0.5  # Example value

    def correct(self, x, y):
        measurement = np.array([[np.float32(x)], [np.float32(y)]])
        return self.kalman.correct(measurement)

    def predict(self):
        prediction = self.kalman.predict()
        # Apply the spatial smoothing term
        state_with_smoothing = prediction + self.lambda_param * (self.spatial_smoothing_matrix @ prediction)
        return state_with_smoothing[0], state_with_smoothing[1]

background_subtractor = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=10, detectShadows=False)

def apply_schlieren_effect(frame, background_frame):
    gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray_background = cv2.cvtColor(background_frame, cv2.COLOR_BGR2GRAY)
    diff = cv2.absdiff(gray_background, gray_frame)
    enhanced_diff = cv2.normalize(diff, None, alpha=0, beta=255, norm_type=cv2.NORM_MINMAX)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced_diff = clahe.apply(enhanced_diff)

    enhanced_diff = cv2.convertScaleAbs(enhanced_diff, alpha=1.5, beta=0)
    
    return enhanced_diff

def apply_colormap(image):
    global colormap_mode
    if (colormap_mode == "color"):
        colormap = plt.get_cmap('plasma')
    else:
        colormap = plt.get_cmap('gray')
    
    norm = Normalize(vmin=0, vmax=255)
    colormap_img = colormap(norm(image))
    colormap_img = (colormap_img[:, :, :3] * 255).astype(np.uint8)
    return colormap_img

def wavelet_motion_estimation(frame1, frame2, wavelet='haar', level=2):
    coeffs1 = wavedec2(frame1, wavelet=wavelet, level=level)
    coeffs2 = wavedec2(frame2, wavelet=wavelet, level=level)
    
    u, v = [], []
    for (cA1, (cH1, cV1, cD1)), (cA2, (cH2, cV2, cD2)) in zip(coeffs1, coeffs2):
        du = cH2 - cH1
        dv = cV2 - cV1
        u.append(du)
        v.append(dv)
    
    return np.mean(u, axis=0), np.mean(v, axis=0)

def process_piv(frame1, frame2, window_size=32, kalman_filter=None, use_wavelet=False):
    height, width = frame1.shape
    u = np.zeros((height // window_size, width // window_size))
    v = np.zeros_like(u)
    window = np.hanning(window_size)[:, None] @ np.hanning(window_size)[None, :]
    window /= np.sum(window)
    
    if use_wavelet:
        u, v = wavelet_motion_estimation(frame1, frame2)
    else:
        for i in range(0, height - window_size + 1, window_size):
            for j in range(0, width - window_size + 1, window_size):
                window1 = frame1[i:i+window_size, j:j+window_size]
                window2 = frame2[i:i+window_size, j:j+window_size]
                window1 = window1 * window
                window2 = window2 * window
                
                fft1 = fft2(window1)
                fft2 = fft2(window2)
                cross_correlation = ifft2(fft1 * np.conj(fft2))
                correlation = np.abs(fftshift(cross_correlation))
                
                peak_loc = np.unravel_index(np.argmax(correlation), correlation.shape)
                displacements = np.array(peak_loc) - np.array(correlation.shape) // 2
                u[i // window_size, j // window_size] = displacements[1]
                v[i // window_size, j // window_size] = displacements[0]

                if kalman_filter:
                    kalman_filter.correct(displacements[1], displacements[0])
                    pred_u, pred_v = kalman_filter.predict()
                    u[i // window_size, j // window_size] = pred_u
                    v[i // window_size, j // window_size] = pred_v

    u = gaussian_filter(u, sigma=1.0)
    v = gaussian_filter(v, sigma=1.0)

    return u, v

def visualize_flow(frame, u, v, step=16):
    flow_image = frame.copy()
    for i in range(0, u.shape[0], step):
        for j in range(0, u.shape[1], step):
            start_point = (j * step, i * step)
            end_point = (int(j * step + u[i, j]), int(i * step + v[i, j]))
            color = (0, 255, 0)
            cv2.arrowedLine(flow_image, start_point, end_point, color, 1, tipLength=0.3)
    return flow_image

def process_frame(frame, background_frame):
    foreground_mask = background_subtractor.apply(frame)
    schlieren_frame = apply_schlieren_effect(frame, background_frame)
    colormap_frame = apply_colormap(schlieren_frame)
    return colormap_frame

def process_video(video_path, canvas, window, loading_label, frame_queue, background_path=None):
    loading_label.config(text="Processing video, please wait...")
    window.update_idletasks()

    cap = cv2.VideoCapture(video_path)
    if background_path:
        background_frame = cv2.imread(background_path)
    else:
        ret, background_frame = cap.read()
        if not ret:
            messagebox.showerror("Error", "Unable to read the video file.")
            return

    background_frame_gray = cv2.cvtColor(background_frame, cv2.COLOR_BGR2GRAY)
    kalman_filter = KalmanFilter()

    def process_and_queue_frames():
        prev_frame = None
        while True:
            ret, frame = cap.read()
            if not ret:
                frame_queue.put(None)
                break
            frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            processed_frame = process_frame(frame, background_frame)
            if prev_frame is not None:
                try:
                    prev_frame_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
                    piv_u, piv_v = process_piv(prev_frame_gray, frame_gray, kalman_filter=kalman_filter)
                except Exception as e:
                    print(f"Error in PIV processing: {e}")
            prev_frame = frame
            frame_queue.put(processed_frame)

        cap.release()
        loading_label.config(text="Processing complete. Displaying video...")
        window.update_idletasks()

    processing_thread = threading.Thread(target=process_and_queue_frames)
    processing_thread.start()

    def display_frame():
        global current_frame
        if paused:
            window.after(10, display_frame)
            return

        frame = frame_queue.get()
        if frame is None:
            loading_label.config(text="")
            return
        
        current_frame = frame

        canvas_width = canvas.winfo_width()
        canvas_height = canvas.winfo_height()
        
        frame_height, frame_width = frame.shape[:2]
        scale = min(canvas_width / frame_width, canvas_height / frame_height)
        new_size = (int(frame_width * scale), int(frame_height * scale))
        resized_frame = cv2.resize(frame, new_size)

        img = Image.fromarray(resized_frame)
        imgtk = ImageTk.PhotoImage(image=img)
        canvas.imgtk = imgtk
        canvas.create_image(0, 0, anchor=tk.NW, image=imgtk)

        window.after(10, display_frame)

    display_frame()

def toggle_colormap():
    global colormap_mode
    colormap_mode = "bw" if colormap_mode == "color" else "color"

def toggle_pause():
    global paused
    paused = not paused

def save_screenshot():
    global current_frame
    if current_frame is not None:
        downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")
        if not os.path.exists(downloads_path):
            os.makedirs(downloads_path)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(downloads_path, f"screenshot_{timestamp}.png")
        cv2.imwrite(filename, cv2.cvtColor(current_frame, cv2.COLOR_RGB2BGR))
        messagebox.showinfo("Screenshot Saved", f"Screenshot saved as {filename}")

def open_file_dialog(canvas, window, loading_label):
    video_path = filedialog.askopenfilename(filetypes=[("Video files", "*.mp4;*.avi;*.mov;*.mkv")])
    if video_path:
        frame_queue = queue.Queue()
        process_video(video_path, canvas, window, loading_label, frame_queue)

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Schlieren Imaging Video Processor")
    root.geometry("800x600")

    button_frame = tk.Frame(root)
    button_frame.pack(side=tk.TOP, fill=tk.X, pady=10)

    upload_button = tk.Button(button_frame, text="Upload Video", command=lambda: open_file_dialog(canvas, root, loading_label))
    upload_button.pack(side=tk.LEFT, padx=5)

    colormap_button = tk.Button(button_frame, text="Toggle Colormap", command=toggle_colormap)
    colormap_button.pack(side=tk.LEFT, padx=5)

    pause_button = tk.Button(button_frame, text="Pause/Play", command=toggle_pause)
    pause_button.pack(side=tk.LEFT, padx=5)

    save_button = tk.Button(button_frame, text="Save Screenshot", command=save_screenshot)
    save_button.pack(side=tk.LEFT, padx=5)

    canvas = tk.Canvas(root, width=800, height=600)
    canvas.pack(fill=tk.BOTH, expand=True)

    loading_label = tk.Label(root, text="")
    loading_label.pack(side=tk.BOTTOM, pady=10)

    root.mainloop()
