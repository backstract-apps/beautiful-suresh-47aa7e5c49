

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-f8b6fafd4850416da3626a17b0fa92fc-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE1MDY4MzAsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjYTE0LWU1MDEtN2YxNi1iMmQxLWJhZGMyNWU4ZjQ2YSJdfSwicnciOnsibnMiOlsiMDE5ZWNhMTQtZTUwMS03ZjE2LWIyZDEtYmFkYzI1ZThmNDZhIl19fSwicmlkIjoiZTdkYTIzNmEtODM0Yy00MjAwLWI1MmQtNjM2NTZmOGFjNmRhIn0.mkphM4_yhBI8ZvY4tl7OQuy6kUlwAM8P-uXa6nQNp5IF4QwsakCuFbdMHyn7Djjrkctrkfx2-kvj33ebDJLJAw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

