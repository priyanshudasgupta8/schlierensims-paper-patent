import cv2
import numpy as np

class KalmanFilter:
    def __init__(self, dt, process_noise_var, measurement_noise_var):
        self.dt = dt

        # State vector [x, y, dx, dy]
        self.state = np.zeros((4, 1))

        # State transition matrix
        self.A = np.array([[1, 0, dt, 0],
                           [0, 1, 0, dt],
                           [0, 0, 1, 0],
                           [0, 0, 0, 1]])

        # Control input matrix (not used here)
        self.B = np.zeros((4, 1))

        # Measurement matrix
        self.H = np.array([[1, 0, 0, 0],
                           [0, 1, 0, 0]])

        # Process noise covariance
        self.Q = process_noise_var * np.eye(4)

        # Measurement noise covariance
        self.R = measurement_noise_var * np.eye(2)

        # Error covariance matrix
        self.P = np.eye(4)

    def predict(self):
        # Predict the next state
        self.state = self.A.dot(self.state)
        self.P = self.A.dot(self.P).dot(self.A.T) + self.Q

    def update(self, measurement):
        # Kalman gain
        S = self.H.dot(self.P).dot(self.H.T) + self.R
        K = self.P.dot(self.H.T).dot(np.linalg.inv(S))

        # Update the state with the new measurement
        y = measurement.reshape(2, 1) - self.H.dot(self.state)
        self.state = self.state + K.dot(y)

        # Update the error covariance matrix
        self.P = (np.eye(4) - K.dot(self.H)).dot(self.P)

    def get_prediction(self):
        return self.state[:2].flatten()
