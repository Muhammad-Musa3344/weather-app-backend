from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import sqlite3
import csv
from fastapi.responses import FileResponse

app = FastAPI(
    title="Weather App Backend",
    description="AI Engineer Intern Technical Assessment - Weather Backend API",
    version="1.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# DATABASE
conn = sqlite3.connect("weather.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS weather_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT,
    temperature REAL,
    description TEXT
)
""")

conn.commit()

# API KEY
API_KEY = "03b661eb953fbb831a0aa4a3cc29ec53"

# MODELS
class CityRequest(BaseModel):
    city: str

class UpdateWeather(BaseModel):
    description: str

# HOME
@app.get("/")
def home():
    return {
        "message": "Weather Backend Running Successfully",
        "developer": "Muhammad Musa",
        "company": "PM Accelerator"
    }

# GET WEATHER + SAVE TO DATABASE
@app.post("/weather")
def get_weather(data: CityRequest):

    city = data.city

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    response = requests.get(url)

    if response.status_code != 200:
        raise HTTPException(status_code=404, detail="City not found")

    weather_data = response.json()

    temperature = weather_data["main"]["temp"]
    description = weather_data["weather"][0]["description"]

    cursor.execute(
        "INSERT INTO weather_history (city, temperature, description) VALUES (?, ?, ?)",
        (city, temperature, description)
    )

    conn.commit()

    return {
        "city": city,
        "temperature": temperature,
        "description": description
    }

# READ HISTORY
@app.get("/history")
def get_history():

    cursor.execute("SELECT * FROM weather_history")

    data = cursor.fetchall()

    return {"history": data}

# UPDATE
@app.put("/update/{record_id}")
def update_weather(record_id: int, updated: UpdateWeather):

    cursor.execute(
        "UPDATE weather_history SET description=? WHERE id=?",
        (updated.description, record_id)
    )

    conn.commit()

    return {"message": "Weather updated successfully"}

# DELETE
@app.delete("/delete/{record_id}")
def delete_record(record_id: int):

    cursor.execute(
        "DELETE FROM weather_history WHERE id=?",
        (record_id,)
    )

    conn.commit()

    return {"message": "Record deleted successfully"}

# EXPORT CSV
@app.get("/export/csv")
def export_csv():

    cursor.execute("SELECT * FROM weather_history")

    data = cursor.fetchall()

    with open("weather_export.csv", "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow(["ID", "City", "Temperature", "Description"])

        writer.writerows(data)

    return FileResponse(
        "weather_export.csv",
        media_type="text/csv",
        filename="weather_export.csv"
    )

# GOOGLE MAP LINK
@app.get("/map/{city}")
def get_map(city: str):

    map_url = f"https://www.google.com/maps/search/{city}"

    return {
        "city": city,
        "google_map": map_url
    }