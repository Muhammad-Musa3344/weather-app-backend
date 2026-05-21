from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
DATABASE_URL = "sqlite:///./weather.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()
class WeatherRecord(Base):
    __tablename__ = "weather_records"

    id = Column(Integer, primary_key=True, index=True)
    city = Column(String, index=True)
    temperature = Column(String)
    condition = Column(String)

Base.metadata.create_all(bind=engine)
@app.post("/save-weather")
def save_weather(city: str):

    db = SessionLocal()

    api_key = "YOUR_OPENWEATHER_API_KEY"

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

    response = requests.get(url)

    data = response.json()

    if response.status_code != 200:
        return {"error": "City not found"}

    weather = WeatherRecord(
        city=data["name"],
        temperature=str(data["main"]["temp"]),
        condition=data["weather"][0]["description"]
    )

    db.add(weather)
    db.commit()
    db.refresh(weather)

    return {
        "message": "Weather saved successfully",
        "data": {
            "id": weather.id,
            "city": weather.city,
            "temperature": weather.temperature,
            "condition": weather.condition
        }
    }
@app.get("/history")
def get_history():

    db = SessionLocal()

    records = db.query(WeatherRecord).all()

    result = []

    for record in records:
        result.append({
            "id": record.id,
            "city": record.city,
            "temperature": record.temperature,
            "condition": record.condition
        })

    return result
@app.delete("/delete/{record_id}")
def delete_record(record_id: int):

    db = SessionLocal()

    record = db.query(WeatherRecord).filter(
        WeatherRecord.id == record_id
    ).first()

    if not record:
        return {"error": "Record not found"}

    db.delete(record)
    db.commit()

    return {"message": "Record deleted successfully"}
