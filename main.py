from fastapi import FastAPI
import psycopg2   # Client is a browser , and uvicorn is software server.both run on single local machine.so URL 127.0.0.1:8000 is universal address for both client and server for local machine.
app = FastAPI()

# @app.get("/users")
# def get_users():
#     return {'message': 'welocome to fastapi'}


connection = psycopg2.connect(
    host='localhost',
    port = '5432',
    database ='postgres',
    user = 'postgres',
    password = 'database' #Ankit@8865
    )

# Get All Students'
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
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM students WHERE id = %s', (id,))  # Execute the query to fetch a single student by ID.,
    row = cursor.fetchone()
    return {
        'id': row[0],
        'name': row[1],
        'course': row[2]
    }