from fastapi import FastAPI,HTTPException
import psycopg2   # Client is a browser , and uvicorn is software server.both run on single local machine.so URL 127.0.0.1:8000 is universal address for both client and server for local machine.
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os  # its single module which is used to access environment variables from .env file.

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials = False,  # Disables sending cookies and authentication headers
    allow_methods=["*"],  # Allows all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allows all headers
)


# @app.get("/users")
# def get_users():
#     return {'message': 'welocome to fastapi'}


# connection = psycopg2.connect(
#     host='localhost',
#     port = '5432',
#     database ='postgres',
#     user = 'postgres',
#     password = 'database' 
#     )

connection = psycopg2.connect(os.getenv('DATABASE_URL'))

class Student(BaseModel):
    id: int = None
    name: str = None
    course: str = None


# Get All Students

@app.get("/students")
def get_all_students():
    cursor = connection.cursor()  # Cursor is object of postgresql database which is used to execute queries and fetch data from database.
    cursor.execute('SELECT * FROM students')  # Execute the query to fetch all students.
    rows = cursor.fetchall()  # Fetchall() method is used to fetch all rows from the result set of a query.

    # print(rows)  # output: Ex., [(1, 'John Doe', 'Computer Science'), (2, 'Jane Smith', 'Mathematics')]       
    
    result = []
    for row in rows:
        result.append({
            "id": row[0],
            "name": row[1],
            'course': row[2]
        })
    cursor.close()  
    return result
    
    # return output:Ex.,  [{'id': 1, 'name': 'John Doe', 'course': 'Computer Science'}, {'id': 2, 'name': 'Jane Smith', 'course': 'Mathematics'}]
    
# Get Single Student by ID

@app.get("/students/{id}") 
def get_single_student(id: int):
    try:
        cursor = connection.cursor()
        cursor.execute('SELECT * FROM students WHERE id = %s', (id,))  # Execute the query to fetch a single student by ID.,
        row = cursor.fetchone()
        cursor.close()
        return {
            'id': row[0],
            'name': row[1],
            'course': row[2]
        }
    except:
        raise HTTPException(status_code=404, detail="ID not found")

# Create a new student

@app.post("/students")
# def create_student_record(student: dict):
def create_student_record(student: Student):
    try:
        cursor = connection.cursor()
        cursor.execute('INSERT INTO students VALUES(%s, %s, %s)', (student.id, student.name, student.course))
        connection.commit()  # Because  we do changes into Database so we need to commit the changes into database.In Get method ,read only so no need to commit changes into database.
        cursor.close()
        raise HTTPException(status_code=201, detail="Student record created successfully")
    except psycopg2.IntegrityError:
        connection.rollback()  # Rollback the transaction to avoid leaving the database in an inconsistent state
        cursor.close()
        raise HTTPException(status_code=400, detail="Student with this ID already exists")


# # Update student record by ID

@app.put('/students/{id}')
def update_student_record(id: int, student: Student):
    try:
        cursor = connection.cursor()
        cursor.execute('UPDATE students SET id=%s, name=%s, course=%s WHERE id=%s', (student.id, student.name, student.course, id))
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404, detail="Invalid ID")
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail="Student record updated successfully")
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400, detail="Student with this ID already exist")


# Partial Update student record by ID

@app.patch('/students/{id}')
def partial_update_student_record(id: int, student: Student):
    try:
        cursor = connection.cursor()
        if(student.id != None):
            cursor.execute('UPDATE students SET id= %s WHERE id = %s', (student.id, id))
        if(student.name != None):
            cursor.execute('UPDATE students SET name = %s WHERE id = %s', (student.name, id))
        if(student.course != None):
            cursor.execute('UPDATE students SET course = %s WHERE id = %s', (student.course, id))
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404, detail="Invalid ID")
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400, detail="Student with this ID already exists")
        

# Delete student record by ID
@app.delete('/students/{id}')
def delete_student_record(id: int):
    cursor = connection.cursor()
    try:
        cursor.execute('DELETE FROM students WHERE id = %s', (id,))
        if cursor.rowcount == 0:
            connection.rollback()
            raise HTTPException(status_code=404, detail="Invalid ID")
        connection.commit()
        return {"detail": "Student record deleted successfully"}
    except psycopg2.Error:
        connection.rollback()
        raise HTTPException(status_code=500, detail="Error occurred while deleting the student record")
    finally:
        cursor.close()

