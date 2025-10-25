import cv2
import numpy as np
from scipy.fft import fft2, ifft2, fftshift
from scipy.ndimage import gaussian_filter
from matplotlib.colors import Normalize
import matplotlib.pyplot as plt
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import filedialog
from tkinter import messagebox
import threading
import queue

# Apply Schlieren effect
def apply_schlieren_effect(frame, background_frame):
    gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray_background = cv2.cvtColor(background_frame, cv2.COLOR_BGR2GRAY)
    diff = cv2.absdiff(gray_background, gray_frame)
    enhanced_diff = cv2.normalize(diff, None, alpha=0, beta=255, norm_type=cv2.NORM_MINMAX)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced_diff = clahe.apply(enhanced_diff)
    return enhanced_diff

# Apply colormap
def apply_colormap(image):
    colormap = plt.get_cmap('plasma')
    norm = Normalize(vmin=0, vmax=255)
    colormap_img = colormap(norm(image))
    colormap_img = (colormap_img[:, :, :3] * 255).astype(np.uint8)
    return colormap_img

# Cross-Correlation-based PIV with FFT
def process_piv(frame1, frame2, window_size=32):
    height, width = frame1.shape
    u = np.zeros((height // window_size, width // window_size))
    v = np.zeros_like(u)
    window = np.hanning(window_size)[:, None] @ np.hanning(window_size)[None, :]
    window /= np.sum(window)
    
    for i in range(0, height - window_size + 1, window_size):
        for j in range(0, width - window_size + 1, window_size):
            window1 = frame1[i:i+window_size, j:j+window_size]
            window2 = frame2[i:i+window_size, j:j+window_size]
            window1 = window1 * window
            window2 = window2 * window
            
            # Compute cross-correlation using FFT
            fft1 = fft2(window1)
            fft2 = fft2(window2)
            cross_correlation = ifft2(fft1 * np.conj(fft2))
            correlation = np.abs(fftshift(cross_correlation))
            
            # Find peak in cross-correlation
            peak_loc = np.unravel_index(np.argmax(correlation), correlation.shape)
            displacements = np.array(peak_loc) - np.array(correlation.shape) // 2
            u[i // window_size, j // window_size] = displacements[1]
            v[i // window_size, j // window_size] = displacements[0]

    # Optional: Apply Gaussian filter to smooth the vectors
    u = gaussian_filter(u, sigma=1.0)
    v = gaussian_filter(v, sigma=1.0)
    
    return u, v

# Process frame
def process_frame(frame, background_frame):
    schlieren_frame = apply_schlieren_effect(frame, background_frame)
    colormap_frame = apply_colormap(schlieren_frame)
    return colormap_frame

# Process video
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

    def process_and_queue_frames():
        prev_frame = None
        while True:
            ret, frame = cap.read()
            if not ret:
                frame_queue.put(None)  # Sentinel value to indicate end of frames
                break
            frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            processed_frame = process_frame(frame, background_frame)
            if prev_frame is not None:
                try:
                    prev_frame_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
                    piv_u, piv_v = process_piv(prev_frame_gray, frame_gray)
                    # Optionally, visualize or combine PIV results with Schlieren data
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
        frame = frame_queue.get()
        if frame is None:
            loading_label.config(text="")
            return
        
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

        window.after(10, display_frame)  # Schedule next frame update to achieve ~100 fps

    display_frame()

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
    upload_button.pack()

    canvas = tk.Canvas(root, width=800, height=600)
    canvas.pack(fill=tk.BOTH, expand=True)

    loading_label = tk.Label(root, text="")
    loading_label.pack(side=tk.BOTTOM, pady=10)

    root.mainloop()
