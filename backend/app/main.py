
from fastapi import FastAPI
from app.database import engine, Base
from app import models
from app.routes.users import router

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="User Management API",
    description="User Registration, Login and JWT Authentication",
    version="1.0.0"
)

app.include_router(router)


@app.get("/")
def home():
    return {"message": "User Management API is running"}
