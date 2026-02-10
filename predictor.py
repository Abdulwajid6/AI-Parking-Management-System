"""
Prediction Module
Predicts future vehicle load using Linear Regression
"""

import numpy as np
from sklearn.linear_model import LinearRegression

class ParkingPredictor:
    def __init__(self, min_samples=5, future_steps=5):
        self.data = []
        self.min_samples = min_samples
        self.future_steps = future_steps
        self.model = LinearRegression()

    def add_data(self, vehicle_count):
        """
        Store vehicle count for prediction
        """
        self.data.append(vehicle_count)

    def predict(self):
        """
        Predict future vehicle count after few minutes
        """
        if len(self.data) < self.min_samples:
            return None

        # Prepare training data
        X = np.arange(len(self.data)).reshape(-1, 1)
        y = np.array(self.data)

        # Train model
        self.model.fit(X, y)

        # Predict future load
        future_index = len(self.data) + self.future_steps
        future_prediction = self.model.predict([[future_index]])

        # Avoid negative predictions
        return max(0, int(future_prediction[0]))
