# app.py
from flask import Flask, render_template, Response
import cv2
import numpy as np

app = Flask(__name__)
capture = cv2.VideoCapture(0)

mode = 'color_map'
tracking_mode = False
prev_frame = None
prev_gray = None
lk_params = dict(winSize=(15, 15), maxLevel=2, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 10, 0.03))

@app.route('/')
def index():
    return render_template('index.html')

def gen_frames():
    global mode, tracking_mode, prev_frame, prev_gray
    while True:
        success, frame = capture.read()
        if not success:
            break
        else:
            width, height = 2048, 1080
            frame = cv2.resize(frame, (width, height))
            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            if tracking_mode and prev_gray is not None:
                flow = cv2.calcOpticalFlowFarneback(prev_gray, gray_frame, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                hsv = np.zeros_like(frame)
                hsv[..., 1] = 255
                mag, ang = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                hsv[..., 0] = ang * 180 / np.pi / 2
                hsv[..., 2] = cv2.normalize(mag, None, 0, 255, cv2.NORM_MINMAX)
                dense_flow = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

                p0 = cv2.goodFeaturesToTrack(prev_gray, mask=None, **dict(maxCorners=100, qualityLevel=0.3, minDistance=7, blockSize=7))
                p1, st, err = cv2.calcOpticalFlowPyrLK(prev_gray, gray_frame, p0, None, **lk_params)
                good_new = p1[st == 1]
                good_old = p0[st == 1]

                for i, (new, old) in enumerate(zip(good_new, good_old)):
                    a, b = new.ravel()
                    c, d = old.ravel()
                    cv2.line(dense_flow, (int(a), int(b)), (int(c), int(d)), (0, 255, 0), 2)
                    cv2.circle(dense_flow, (int(a), int(b)), 5, (0, 255, 0), -1)

                display_frame = dense_flow
            else:
                if prev_frame is not None:
                    diff_frame = cv2.absdiff(gray_frame, prev_frame)
                    sensitive_frame = cv2.convertScaleAbs(diff_frame, alpha=10, beta=0)
                    _, thresholded_frame = cv2.threshold(sensitive_frame, 30, 255, cv2.THRESH_BINARY)
                    if mode == 'color_map':
                        display_frame = cv2.applyColorMap(thresholded_frame, cv2.COLORMAP_JET)
                    else:
                        display_frame = cv2.cvtColor(thresholded_frame, cv2.COLOR_GRAY2RGB)
                else:
                    display_frame = frame

            ret, buffer = cv2.imencode('.jpg', display_frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

            prev_frame = gray_frame
            prev_gray = gray_frame

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/toggle_mode')
def toggle_mode():
    global mode
    mode = 'black_white' if mode == 'color_map' else 'color_map'
    return ('', 204)

@app.route('/toggle_tracking')
def toggle_tracking():
    global tracking_mode
    tracking_mode = not tracking_mode
    return ('', 204)


if __name__ == '__main__':
    app.run(debug=True)
