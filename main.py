import pickle
import numpy as np
import duckdb
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from apscheduler.schedulers.background import BackgroundScheduler
from fetch_data import fetch_current_weather
from datetime import datetime

# Load model
with open("model.pkl", "rb") as f:
    model = pickle.load(f)

# Database
con = duckdb.connect("live.db")
con.execute("""
    CREATE TABLE IF NOT EXISTS live_predictions (
        id              INTEGER,
        timestamp       VARCHAR,
        hour_of_day     INTEGER,
        temperature     DOUBLE,
        wind_speed      DOUBLE,
        is_weekend      INTEGER,
        demand          DOUBLE,
        predicted_price DOUBLE
    )
""")

app = FastAPI()
templates = Jinja2Templates(directory="templates")

def run_prediction():
    """Fetch weather, predict price, save to DB."""
    try:
        weather = fetch_current_weather()
        features = np.array([[
            weather["hour_of_day"],
            weather["temperature"],
            weather["wind_speed"],
            weather["is_weekend"],
            weather["demand"]
        ]])
        predicted_price = round(float(model.predict(features)[0]), 2)

        count = con.execute("SELECT COUNT(*) FROM live_predictions").fetchone()[0]
        con.execute("""
            INSERT INTO live_predictions VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            count + 1,
            weather["fetched_at"],
            weather["hour_of_day"],
            weather["temperature"],
            weather["wind_speed"],
            weather["is_weekend"],
            weather["demand"],
            predicted_price
        ])
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Predicted: £{predicted_price}/MWh")
    except Exception as e:
        print(f"Pipeline error: {e}")

# Run once on startup, then every 2 minutes
run_prediction()
scheduler = BackgroundScheduler()
scheduler.add_job(run_prediction, "interval", minutes=2)
scheduler.start()

# --- API endpoints ---

@app.get("/latest")
def latest():
    row = con.execute("""
        SELECT * FROM live_predictions ORDER BY id DESC LIMIT 1
    """).fetchone()
    if not row:
        return {"error": "No data yet"}
    return {
        "id": row[0], "timestamp": row[1], "hour_of_day": row[2],
        "temperature": row[3], "wind_speed": row[4],
        "is_weekend": row[5], "demand": row[6], "predicted_price": row[7]
    }

@app.get("/history")
def history():
    rows = con.execute("""
        SELECT * FROM live_predictions ORDER BY id DESC LIMIT 50
    """).fetchall()
    return [
        {
            "id": r[0], "timestamp": r[1], "hour_of_day": r[2],
            "temperature": r[3], "wind_speed": r[4],
            "is_weekend": r[5], "demand": r[6], "predicted_price": r[7]
        }
        for r in rows
    ]

# --- Live dashboard ---

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(
    request=request,
    name="dashboard.html",
    context={}
)