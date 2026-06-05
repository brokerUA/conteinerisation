import os
import psycopg2
from fastapi import FastAPI

app = FastAPI()


def check_db() -> str:
    try:
        conn = psycopg2.connect(os.environ["DATABASE_URL"], connect_timeout=3)
        conn.close()
        return "ok"
    except Exception:
        return "unavailable"


@app.get("/")
def read_root():
    return {"message": "Hello from Docker course 🚀", "db": check_db()}


@app.get("/health")
def health():
    return {"status": "ok"}