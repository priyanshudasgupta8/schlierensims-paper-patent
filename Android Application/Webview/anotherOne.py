from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.button import Button
from kivy.uix.slider import Slider
from kivy.clock import Clock
from kivy.graphics.texture import Texture
import cv2
import numpy as np

class VideoProcessingApp(App):
    def build(self):
        self.capture = cv2.VideoCapture(0)
        self.image = Image()
        self.mode = 'color_map'  # Default mode is color map
        self.width = 2048
        self.height = 1080

        layout = BoxLayout(orientation='vertical')

        # Image and button layout
        img_layout = BoxLayout(orientation='vertical', size_hint=(1, 0.85))
        img_layout.add_widget(self.image)

        btn_layout = BoxLayout(orientation='horizontal', size_hint=(1, 0.1), padding=10, spacing=10)
        btn_start = Button(text='Start', size_hint_x=None, width=150)
        btn_start.bind(on_press=self.start_video)
        btn_layout.add_widget(btn_start)

        btn_toggle = Button(text='Switch to Black & White', size_hint_x=None, width=150)
        btn_toggle.bind(on_press=self.toggle_mode)
        btn_layout.add_widget(btn_toggle)

        btn_track = Button(text='Enable Tracking', size_hint_x=None, width=150)
        btn_track.bind(on_press=self.toggle_tracking_mode)
        btn_layout.add_widget(btn_track)

        # Add a slider for dynamic adjustment
        self.slider = Slider(min=30, max=120, value=60, size_hint=(1, 0.05))
        self.slider.bind(value=self.update_fps)

        # Add image and buttons to the main layout
        layout.add_widget(img_layout)
        layout.add_widget(btn_layout)
        layout.add_widget(self.slider)

        self.paused = False
        self.prev_frame = None
        self.fps = 60
        self.tracking_mode = False
        self.prev_gray = None
        self.lk_params = dict(winSize=(15, 15), maxLevel=2, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 10, 0.03))
        return layout

    def start_video(self, instance):
        if not self.paused:
            Clock.schedule_interval(self.update_frame, 1.0 / self.fps)  # Update frame at the set FPS

    def toggle_mode(self, instance):
        self.mode = 'black_white' if self.mode == 'color_map' else 'color_map'
        instance.text = 'Switch to Color Map' if self.mode == 'black_white' else 'Switch to Black & White'

    def toggle_tracking_mode(self, instance):
        self.tracking_mode = not self.tracking_mode
        instance.text = 'Disable Tracking' if self.tracking_mode else 'Enable Tracking'

    def update_fps(self, instance, value):
        self.fps = int(value)
        Clock.unschedule(self.update_frame)
        Clock.schedule_interval(self.update_frame, 1.0 / self.fps)

    def update_frame(self, dt):
        if self.paused:
            return
        
        ret, frame = self.capture.read()
        if not ret:
            return

        # Resize frame while maintaining aspect ratio
        frame = cv2.resize(frame, (self.width, self.height))

        # Convert frame to grayscale
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        if self.tracking_mode and self.prev_gray is not None:
            # Calculate dense optical flow using Farneback method
            flow = cv2.calcOpticalFlowFarneback(self.prev_gray, gray_frame, None, 0.5, 3, 15, 3, 5, 1.2, 0)

            # Visualize the dense optical flow
            hsv = np.zeros_like(frame)
            hsv[..., 1] = 255

            mag, ang = cv2.cartToPolar(flow[..., 0], flow[..., 1])
            hsv[..., 0] = ang * 180 / np.pi / 2
            hsv[..., 2] = cv2.normalize(mag, None, 0, 255, cv2.NORM_MINMAX)
            dense_flow = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

            # Combine with Lucas-Kanade method
            p0 = cv2.goodFeaturesToTrack(self.prev_gray, mask=None, **dict(maxCorners=100, qualityLevel=0.3, minDistance=7, blockSize=7))
            p1, st, err = cv2.calcOpticalFlowPyrLK(self.prev_gray, gray_frame, p0, None, **self.lk_params)

            # Select good points
            good_new = p1[st == 1]
            good_old = p0[st == 1]

            for i, (new, old) in enumerate(zip(good_new, good_old)):
                a, b = new.ravel()
                c, d = old.ravel()
                cv2.line(dense_flow, (int(a), int(b)), (int(c), int(d)), (0, 255, 0), 2)
                cv2.circle(dense_flow, (int(a), int(b)), 5, (0, 255, 0), -1)

            display_frame = dense_flow
        else:
            # Background Oriented Schlieren (BOS) processing
            if self.prev_frame is not None:
                # Compute difference between current and previous frames
                diff_frame = cv2.absdiff(gray_frame, self.prev_frame)
                
                # Enhance sensitivity of differences
                sensitive_frame = cv2.convertScaleAbs(diff_frame, alpha=10, beta=0)
                
                # Apply thresholding
                _, thresholded_frame = cv2.threshold(sensitive_frame, 30, 255, cv2.THRESH_BINARY)

                # Choose visualization mode
                if self.mode == 'color_map':
                    # Convert to color map for better visualization
                    display_frame = cv2.applyColorMap(thresholded_frame, cv2.COLORMAP_JET)
                else:
                    # Use black and white mode
                    display_frame = cv2.cvtColor(thresholded_frame, cv2.COLOR_GRAY2RGB)
            else:
                display_frame = frame

        # Convert frame to texture
        buf = cv2.flip(display_frame, 0).tobytes()
        texture = Texture.create(size=(self.width, self.height), colorfmt='rgb')
        texture.blit_buffer(buf, colorfmt='rgb', bufferfmt='ubyte')
        self.image.texture = texture

        self.prev_frame = gray_frame
        self.prev_gray = gray_frame

    def on_stop(self):
        self.capture.release()

if __name__ == '__main__':
    VideoProcessingApp().run()
