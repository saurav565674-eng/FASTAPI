from fastapi import FastAPI, HTTPException
import mysql.connector
from pydantic import BaseModel
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

class Student(BaseModel):
    name : str
    email : str
    course : str

class StuddentUpdate(BaseModel):
    name: str | None = None
    email : str | None = None
    course : str | None = None


@app.get("/")
def home():
    return {"message" : "Welcome to FastAPI"}

@app.get("/health")
def checK_health():
    try:
        connection = get_db_connection()

        if connection.is_connected():
            connection.close()

            return {"Status": "Ok",
                "message": "server is running fine",
                "Database" : "Connection is established"}
        
    except mysql.connector.Error as error:
        return {
            {"Status" : "Error",
             "Message" : str(error)}
        }




def get_db_connection():
    connection = mysql.connector.connect(
        host = "localhost",
        user = "root",
        password = os.getenv("db_pass"),
        database = os.getenv("db_name")
        )

    return connection

@app.post("/students",status_code=201)
def create_student(student: Student):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
            insert into stud(name, email, course) values(%s, %s, %s)
                                  """

    values = (
        student.name,
        student.email,
        student.course
    )

    cursor.execute(query,values)
    connection.commit()
    student_id = cursor.lastrowid

    connection.close()
    cursor.close()

    return {
        "Message" : "Created Student Sucessfully!",
        "ID" : f"{student_id}"
    }

@app.get("/students",status_code=200)
def get_student():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "select * from stud"

    cursor.execute(query)

    students = cursor.fetchall()
    connection.close()
    cursor.close()

    return {
        "Students": students
                }

@app.get("/students/{student_id}",status_code=200)
def get_student(student_id : int):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "select * from stud where id=%s"

    cursor.execute(query, (student_id,))

    student = cursor.fetchall()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found!"
        )

    return student

@app.put("/students/{student_id}",status_code=200)
def update_student(student_id : int , student: Student):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = "update stud set name=%s,email=%s, course = %s where id = %s"

    values = (student.name,student.email,student.course,student_id)
    cursor.execute(query,values)
    connection.commit()

    updated_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if updated_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found!"
        )

    return "Student updated Sucessfully"

@app.delete("/students/{student_id}",status_code=204)
def delete_student(student_id : int):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = "delete from stud where id = %s"
    

    cursor.execute(query,(student_id,))

    connection.commit()

    updated_row = cursor.rowcount


    cursor.close()
    connection.close()

    if updated_row == 0:
        raise HTTPException(
            status_code=404,
            detail= "Student not found"
        )

    return "Delete Student sucessfully"



@app.patch("/students/{student_id}")
def updateStudent(student_id : int, student : StuddentUpdate):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("select * from stud where id=%s",(student_id,))

    existing_student = cursor.fetchone()

    if existing_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    if student.name is not None:
        cursor.execute("update stud set name=%s where id=%s",(student.name,student_id))

    if student.email is not None:
        cursor.execute("update stud set email=%s where id=%s",(student.email,student_id))

    if student.course is not None:
        cursor.execute("update stud set course=%s where id=%s",(student.course,student_id))

    connection.commit()
    cursor.close()
    connection.close()

    return {"message" : "Students details updated sucessfully!"}