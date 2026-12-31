from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from psycopg.rows import dict_row
import psycopg
import joblib
import os
import hmac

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
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TextRequest(BaseModel):
    text: str


def get_db_connection():
    required_vars = [
        "DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD"
    ]

    if any(not os.getenv(var) for var in required_vars):
        raise HTTPException(
            status_code=503,
            detail="Database configuration is incomplete"
        )

    try:
        return psycopg.connect(
            host=os.environ["DB_HOST"],
            port=os.getenv("DB_PORT", "5432"),
            dbname=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            sslmode=os.getenv("DB_SSLMODE", "require"),
            connect_timeout=10,
            row_factory=dict_row
        )
    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to the database"
        )


@app.get("/")
def home():
    return {"message": "Sentiment Analysis API is running"}


@app.post("/predict")
def predict(request: TextRequest):
    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Text cannot be empty"
        )

    prediction = str(model.predict([request.text])[0])

    # Save the prediction to Pukki PostgreSQL
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO sentiment_results
                    (input_text, sentiment)
                    VALUES (%s, %s)
                    """,
                    (request.text, prediction)
                )
    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Prediction was made but could not be saved"
        )

    return {
        "text": request.text,
        "sentiment": prediction
    }


@app.get("/results")
def get_results(api_key: str = Query(...)):
    expected_key = os.getenv("API_KEY")

    if not expected_key:
        raise HTTPException(
            status_code=503,
            detail="API key is not configured"
        )

    if not hmac.compare_digest(api_key, expected_key):
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, input_text, sentiment, created_at
                    FROM sentiment_results
                    ORDER BY id
                    """
                )
                results = cur.fetchall()

        return results

    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Could not retrieve results from the database"
        )
