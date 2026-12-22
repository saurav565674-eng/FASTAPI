from fastapi import FastAPI
from pydantic import BaseModel
from pymongo import MongoClient
from bson import ObjectId

app = FastAPI()

# MongoDB Connection
client = MongoClient("mongodb://localhost:27017/")

# Select Database
db = client["student_db"]

# Select Collection
students_collection = db["stud"]


@app.get("/health")
def check_health():
    return {
        "message": "FastAPI with MongoDB is running"
    }

@app.get("/db_chk")
def check_db():
    try:
        client.admin.command("ping")
        return {
            "message":"Mongodb connected successfully"
        }
    except Exception as e:
        return {
            "message":"mongo is not connected",
            "error":str(e)
        }


