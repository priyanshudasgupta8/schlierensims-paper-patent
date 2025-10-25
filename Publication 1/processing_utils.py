import cv2
import numpy as np

def enhance_sensitivity(diff_frame, scale=20):
    enhanced_frame = cv2.convertScaleAbs(diff_frame, alpha=scale, beta=0)
    return enhanced_frame

def enhance_sensitivity_high(diff_frame, scale=40):
    enhanced_frame = cv2.convertScaleAbs(diff_frame, alpha=scale, beta=0)
    return enhanced_frame

def resize_frame(frame, target_width, target_height):
    return cv2.resize(frame, (target_width, target_height), interpolation=cv2.INTER_LINEAR)

def temporal_smoothing(frame, prev_frames, num_frames=5):
    prev_frames.append(frame)
    if len(prev_frames) > num_frames:
        prev_frames.pop(0)
    avg_frame = np.mean(prev_frames, axis=0).astype(np.uint8)
    return avg_frame, prev_frames

def apply_filter(frame, filter_type):
    if filter_type == "Gaussian Blur":
        return cv2.GaussianBlur(frame, (5, 5), 0)
    elif filter_type == "Median Blur":
        return cv2.medianBlur(frame, 5)
    elif filter_type == "Bilateral Filter":
        return cv2.bilateralFilter(frame, 9, 75, 75)
    elif filter_type == "Histogram Equalization":
        if len(frame.shape) == 2:  # Grayscale image
            return cv2.equalizeHist(frame)
        elif len(frame.shape) == 3:  # Color image
            ycrcb = cv2.cvtColor(frame, cv2.COLOR_BGR2YCrCb)
            ycrcb[:, :, 0] = cv2.equalizeHist(ycrcb[:, :, 0])
            return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)
    else:
        return frame
