# Testing automatic GitHub webhook deployment 

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import os

# Load the trained sentiment model
model = joblib.load("sentiment_model.pkl")

DEBUG = os.getenv("DEBUG", "false").lower() == "true"

app = FastAPI(
    title="Sentiment Analysis API",
    debug=DEBUG
)

# Allow requests from the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this to your frontend URL later
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TextRequest(BaseModel):
    text: str

@app.get("/")
def home():
    return {"message": "Sentiment Analysis API is running"}

@app.post("/predict")
def predict(request: TextRequest):
    if not request.text.strip():
        return {"error": "Text cannot be empty"}

    prediction = model.predict([request.text])[0]

    return {
        "text": request.text,
        "sentiment": prediction
    }
