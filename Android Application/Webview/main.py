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
        return layout

    def start_video(self, instance):
        if not self.paused:
            Clock.schedule_interval(self.update_frame, 1.0 / self.fps)  # Update frame at the set FPS

    def toggle_mode(self, instance):
        self.mode = 'black_white' if self.mode == 'color_map' else 'color_map'
        instance.text = 'Switch to Color Map' if self.mode == 'black_white' else 'Switch to Black & White'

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

            # Convert frame to texture
            buf = cv2.flip(display_frame, 0).tobytes()
            texture = Texture.create(size=(self.width, self.height), colorfmt='rgb')
            texture.blit_buffer(buf, colorfmt='rgb', bufferfmt='ubyte')
            self.image.texture = texture

        self.prev_frame = gray_frame

    def on_stop(self):
        self.capture.release()

if __name__ == '__main__':
    VideoProcessingApp().run()
