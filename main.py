from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel, Field, EmailStr, ValidationError, field_validator, computed_field
import json
import os
import threading  # FIX: lock so two simultaneous writes can't corrupt students.json

app = FastAPI()

# FIX: build the path from THIS file's folder. Before, "students.json" was relative to
# whatever folder you started the server from, so starting it elsewhere returned a 500.
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.json")

# Lock used by the write endpoints (create / update / delete)
data_lock = threading.Lock()


@app.get(
    "/"
)  # Endpoint for the root path -> where on the URL the API is hosted, this is the default endpoint
def greeting():
    return {"message": "Hello, World!"}


@app.get("/hello")
def hello():
    return {"message": "Hello from the /hello endpoint!"}


"""
HTTP Methods:
- GET: Retrieve data from the server (e.g., fetching a resource).
- POST: Send data to the server to create a new resource.
- PUT: Update an existing resource on the server.
- DELETE: Remove a resource from the server.

"""


# Helper function to read data from the JSON file
def get_data():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# Helper function to write data back to the JSON file (used by create / update / delete)
def save_data(data):
    # FIX: write to a temp file first, then swap it in, so a crash mid-write can't leave a broken file
    tmp_path = DATA_FILE + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)  # indent=4 keeps the file readable
    os.replace(tmp_path, DATA_FILE)


@app.get("/students")
def get_students():
    return get_data()


# This is our path parameter.
@app.get("/student/{student_id}")
def get_student_by_id(
    student_id: str = Path(..., description="The ID of the student to retrieve")
):
    data = get_data()
    if student_id not in data:
        raise HTTPException(
            status_code=404, detail=f"Student not found of id: {student_id}"
        )
    return data[student_id]


"""
http://localhost:8000/filter?course=Python
? -> after this our query parameters are passed
course=Python -> this is key-value pair, key is course and value is Python

"""


@app.get("/filter")
def filter_students(
    course: str = Query(None, description="show only students of this course")
):
    data = get_data()
    if course is None:
        return data

    filtered = {}
    for student_id, info in data.items():
        if info["course"].lower() == course.lower():
            filtered[student_id] = info

    return filtered


"""
http://localhost:8000/sort?sort_by=marks,age,name&order=asc,desc,asc
"""
SORT_FIELDS = ["marks", "age", "name"]
SORT_ORDERS = ["asc", "desc"]


@app.get("/sort")
def sort_students(
    sort_by: str = Query(
        None, description="Sort by marks, name, age", example=["marks"]
    ),
    order: str = Query(
        None, description="Order of sorting, asc or desc", examples=["asc", "desc"]
    ),
):
    # if the given sort_by input dosn't belongs to may (marks, name, age) then we will raise error

    if sort_by not in SORT_FIELDS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid sort_by {sort_by}. Must be one of {SORT_FIELDS}",
        )

    # if the given order input dosn't belongs to may (asc, desc) then we will raise error
    if order not in SORT_ORDERS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid order {order}. Must be one of {SORT_ORDERS}",
        )

    data = get_data()

    # step1 Turn the directory into a list, putting the ID inside each student dictionary
    student = []
    for student_id, info in data.items():
        info["id"] = student_id
        student.append(info)

    # step2 Sort the list based on the given sort_by and order
    # step2 Sort the list based on the given sort_by and order
    reverse = order == "desc"
    student.sort(key=lambda x: x[sort_by], reverse=reverse)
    return student


"""
PAGINATION
http://localhost:8000/paginate?page=1&limit=2

page -> which page we want to see
limit -> how many students(records) we want to see per page

Formula:
start = (page - 1) * limit
end = start + limit
"""


@app.get("/paginate")
def paginate_students(
    page: int = Query(1, ge=1, description="which page you want (start from 1)"),
    limit: int = Query(2, ge=1, le=100, description="Number of students per page"),
):
    data = get_data()

    # Turn the dictionary into a list, putting the ID inside each student dictionary
    student = []
    for student_id, info in data.items():
        info["id"] = student_id
        student.append(info)

    # Apply pagination
    start = (page - 1) * limit
    end = start + limit

    page_students = student[start:end]

    total_students = len(student)

    return {
        "page": page,
        "limit": limit,
        "total_students": total_students,
        "students": page_students,
    }


"""
CRUD ENDPOINTS (moved here from pydantic.py, which was a practice file with many bugs)
- POST   /create             -> Create a student   (body = Student JSON)
- PUT    /update/{student_id} -> Update some fields (body = StudentUpdate JSON, partial is OK)
- DELETE /delete/{student_id} -> Delete a student
"""


# A student must be valid before we save it. FastAPI reads the body and checks it here (bad data -> 422).
class Student(BaseModel):
    id: str = Field(..., examples=["S002"], min_length=1, max_length=20, pattern=r"^[A-Za-z0-9_-]+$")
    name: str = Field(..., min_length=2, max_length=50)
    age: int = Field(..., gt=0, lt=100)
    course: str = Field(..., max_length=50)
    marks: int = Field(..., ge=0, le=100)
    email: EmailStr

    # Custom Rule: name must contain only letters and spaces
    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        # FIX: the original had `.isalpha` with no () -> it was always True, so the rule never ran
        if not value.replace(" ", "").isalpha():
            raise ValueError("Name must contain only letters and spaces")
        return value.title()

    # Computed grade, calculated from marks (not stored in students.json)
    @computed_field
    @property
    def grade(self) -> str:
        if self.marks >= 90:
            return "A+"
        elif self.marks >= 80:
            return "A"
        elif self.marks >= 70:
            return "B"
        elif self.marks >= 60:
            return "C"
        else:
            return "F"


class StudentUpdate(BaseModel):
    # FIX: every field is optional, including email. Before, email was required,
    # so a frontend that only changed "marks" always got a 422 error.
    name: str | None = Field(None, min_length=2, max_length=50)
    age: int | None = Field(None, gt=0, lt=100)
    course: str | None = Field(None, max_length=50)
    marks: int | None = Field(None, ge=0, le=100)
    email: EmailStr | None = None


@app.post("/create", status_code=201)
def create_student(student: Student):
    with data_lock:
        data = get_data()
        if student.id in data:
            raise HTTPException(
                status_code=400,
                detail=f"Student with ID '{student.id}' already exists",
            )
        # FIX: the original code used an undefined variable (Student_id) and a misspelled exception.
        # We keep "id" in the saved record, the same as the records already in students.json.
        data[student.id] = student.model_dump(exclude={"grade"})
        save_data(data)

    return {"message": "Student created successfully", "student": student}


@app.put("/update/{student_id}")
def update_student(
    student_updates: StudentUpdate,
    student_id: str = Path(
        ..., description="The ID of the student", examples=["S001"]
    ),
):
    with data_lock:
        data = get_data()
        if student_id not in data:
            raise HTTPException(
                status_code=404, detail=f"Student with ID '{student_id}' not found"
            )

        # STEP 1: The student as it is right now (without id/grade, so we can rebuild it cleanly)
        existing = dict(data[student_id])
        existing.pop("id", None)
        existing.pop("grade", None)

        # STEP 2: ONLY the fields the client actually sent (and not null)
        updates = student_updates.model_dump(exclude_unset=True, exclude_none=True)

        # STEP 3: Copy the new values on top of the old ones
        existing.update(updates)

        # STEP 4: Check the final student again with the full rules
        try:
            student = Student(id=student_id, **existing)
        except ValidationError as error:
            # Return readable messages (raw pydantic errors can't always be sent as JSON)
            messages = [
                f"{'.'.join(str(part) for part in err['loc'])}: {err['msg']}"
                for err in error.errors()
            ]
            raise HTTPException(status_code=422, detail=messages)

        data[student_id] = student.model_dump(exclude={"grade"})
        save_data(data)

    return {"message": "Student updated successfully", "student": student}


@app.delete("/delete/{student_id}")
def delete_student(
    student_id: str = Path(
        ..., description="The ID of the student", examples=["S001"]
    )
):
    with data_lock:
        data = get_data()

        # FIX: the original checked an undefined variable (studdent_id)
        if student_id not in data:
            raise HTTPException(
                status_code=404, detail=f"Student with ID '{student_id}' not found"
            )

        del data[student_id]
        save_data(data)

    return {"message": f"Student {student_id} deleted successfully"}
