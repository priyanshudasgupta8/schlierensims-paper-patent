import cv2
import os
from datetime import datetime
from processing_utils import enhance_sensitivity, enhance_sensitivity_high, temporal_smoothing, apply_filter, resize_frame
from exceptions import CameraError
from kalman_utils import KalmanFilter

def open_camera(index):
    cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        raise CameraError(f"Camera index {index} not available.")
    return cap

def process_video(width, height, fps, playback_speed, frame_type, sensitivity_type, filter_type, use_kalman):
    global recording, out, start_time
    try:
        cap = open_camera(1)
    except CameraError:
        cap = open_camera(0)
    
    target_width = int(width)
    target_height = int(height)
    fps = int(fps)
    playback_speed = float(playback_speed)
    playback_delay = int(1000 / (fps * playback_speed))
    
    if not cap.isOpened():
        messagebox.showerror("Error", "Could not open video.")
        return
    
    ret, prev_frame = cap.read()

    if not ret:
        messagebox.showerror("Error", "Could not read frame.")
        cap.release()
        return
    prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)

    threshold_value = 20  
    blur_kernel_size = (3, 3)
    prev_frames = []
    paused = False

    if use_kalman:
        dt = 1.0 / fps
        process_noise_var = 1e-2
        measurement_noise_var = 1e-1
        kalman = KalmanFilter(dt, process_noise_var, measurement_noise_var)

    while True:
        if not paused:
            ret, frame = cap.read()
            if not ret:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray_blurred = cv2.GaussianBlur(gray, blur_kernel_size, 0)
            prev_gray_blurred = cv2.GaussianBlur(prev_gray, blur_kernel_size, 0)
            diff_frame = cv2.absdiff(gray_blurred, prev_gray_blurred)

            if sensitivity_type == "High Sensitivity":
                sensitive_frame = enhance_sensitivity_high(diff_frame)
            else:
                sensitive_frame = enhance_sensitivity(diff_frame)
            
            _, thresholded_frame = cv2.threshold(sensitive_frame, threshold_value, 255, cv2.THRESH_BINARY)
            smoothed_frame, prev_frames = temporal_smoothing(thresholded_frame, prev_frames)
            color_mapped_frame = cv2.applyColorMap(sensitive_frame, cv2.COLORMAP_MAGMA)

            filtered_frame = apply_filter(frame, filter_type)
            resized_filtered_frame = resize_frame(filtered_frame, target_width, target_height)
            resized_sensitive_frame = resize_frame(sensitive_frame, target_width, target_height)
            resized_smoothed_frame = resize_frame(smoothed_frame, target_width, target_height)
            resized_color_mapped_frame = resize_frame(color_mapped_frame, target_width, target_height)

            if frame_type == "Difference":
                display_frame = resize_frame(sensitive_frame, int(target_width * 0.2), int(target_height * 0.2))
            elif frame_type == "Threshold":
                display_frame = resize_frame(smoothed_frame, int(target_width * 0.2), int(target_height * 0.2))
            elif frame_type == "Colormap":
                display_frame = resize_frame(color_mapped_frame, int(target_width * 0.2), int(target_height * 0.2))
            elif frame_type == "Filtered":
                display_frame = resize_frame(filtered_frame, int(target_width * 0.2), int(target_height * 0.2))

            if use_kalman:
                measurement = np.array([gray.mean(), gray.mean()])
                kalman.update(measurement)
                prediction = kalman.get_prediction()
                cv2.putText(display_frame, f"Pred: {prediction}", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            if recording:
                timer = (datetime.now() - start_time).seconds
                cv2.putText(display_frame, f"Recording: {timer}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                out.write(frame)

            cv2.imshow('Output Frame', display_frame)

            prev_gray = gray

        key = cv2.waitKey(playback_delay) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('p'):
            paused = not paused
        elif key == ord('r'):
            if not recording:
                recording = True
                start_time = datetime.now()
                output_path = os.path.join(os.path.expanduser("~"), "Downloads", "live_feed_recording.mp4")
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                out = cv2.VideoWriter(output_path, fourcc, fps, (display_frame.shape[1], display_frame.shape[0]))
                if not out.isOpened():
                    print("Error: Could not open video writer.")
                    recording = False
                else:
                    print(f"Recording started: {output_path}")
            else:
                recording = False
                out.release()
                print("Recording stopped and file saved.")
        if recording:
            monkey = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            out.write(monkey)

    cap.release()
    cv2.destroyAllWindows()
