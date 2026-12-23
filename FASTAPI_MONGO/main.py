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

class Students(BaseModel):
    name:str
    email:str
    course:str

class StudentsUpdate(BaseModel):
    name:str|None=None
    email:str|None=None
    course:str|None=None

def format_student(student):
    return{
        "id":str(student["_id"]),
        "name":student["name"],
        "email":student["email"],
        "course":student["course"]
    }

@app.post("/update")
def stud_update(student:StudentsUpdate):
    Sdata=student.model_dump()
    result=students_collection.insert_one(Sdata)
    return {
        "message":"Student created successfully",
        "student_id":str(result.inserted_id)
    }

@app.get("/find")
def get_students():
    students = students_collection.find()
    results=[]
    for student in students:
        results.append(format_student(student))
    return results

@app.get("/find_all/{student_id}")
def get_students(student_id:str):
    students=students_collection.find_one(ObjectId(student_id))
    
    return format_student(students)

@app.get("/findall{stud_id}")
def get_if_stud(stud_id:str):
    if not ObjectId.is_valid(stud_id):
        raise Exception(
            status_code=400,
            detail="INvalid student ID"
        )
    students=students_collection.find_one({
        "_id": ObjectId(stud_id)})
    if students is None:
        raise HTTPException(
            status_code=401,
            detail="student not found"
        ) 
    return format_student(students)

@app.put("/update_stud/{stud_id}")
def upadte_student(stud_id:str,stud:StudentsUpdate):
    if not ObjectId.is_valid(stud_id):
        raise HTTPException(
            status_code=400,
            detail="INvalid student ID"   
        )
    sdata=stud.model_dump()
    result=students_collection.update_one({"_id":ObjectId(stud_id)},
        {"$set":sdata}
    )
    if result.matched_count==0:
        raise HTTPException(
            status_code=401,
            detail="student not found"           
        )
    return {
            "message":"succes"
            }

@app.patch("/update_stud/{student_id}")
def patch_student(student_id: str, student:StudentsUpdate):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    existing_student = students_collection.find_one({
        "_id": ObjectId(student_id)
    })

    if existing_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    if student.name is not None:
        students_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"name": student.name}}
        )

    if student.email is not None:
        students_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"email": student.email}}
        )

    if student.course is not None:
        students_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"course": student.course}}
        )

    return {
        "message": "Student details updated successfully"
    }

@app.delete("/del/{stud_id}")
def delete_student(stud_id: str):

    if not ObjectId.is_valid(stud_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    result = students_collection.delete_one({
        "_id": ObjectId(stud_id)
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student deleted successfully"
    }