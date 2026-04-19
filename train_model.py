import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import pickle

np.random.seed(42)
n = 2000

hour_of_day = np.random.randint(0, 24, n)
temperature = np.random.uniform(-5, 35, n)
wind_speed = np.random.uniform(0, 25, n)
is_weekend = np.random.randint(0, 2, n)
demand = np.random.uniform(20000, 45000, n)

price = (
    50
    + (hour_of_day - 12) ** 2 * 0.3
    + (20 - temperature) * 0.9
    + (12 - wind_speed) * 1.3
    + is_weekend * -6
    + (demand - 30000) * 0.001
    + np.random.normal(0, 3, n)
)

X = pd.DataFrame({
    "hour_of_day": hour_of_day,
    "temperature": temperature,
    "wind_speed": wind_speed,
    "is_weekend": is_weekend,
    "demand": demand
})
y = price

model = LinearRegression()
model.fit(X, y)

with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Model trained and saved.")