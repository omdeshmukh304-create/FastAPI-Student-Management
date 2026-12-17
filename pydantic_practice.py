"""
PYDANTIC FUNDAMENALS

mac :- pip3 install pydantic
win :- pip install pydantic


"""

"""
STEP 1 - The Problem
A normal dictionary that accepts ANYTHING. NOBODY checks the data

"""

bad_student = {"name": "", "age": "Twenty", "marks": 150, "email": "not-an-email"}

print(bad_student)

"""
Step 2 - BASEMODEL + TYPE HINTS
we describe a student ONCE. Python check every student againt it

"""
from pydantic import BaseModel, Field, EmailStr, field_validator, computed_field

# class simpleStudent(BaseModel): #Pydantic Model
#     name : str
#     age : int
#     marks : int

# s = simpleStudent(name="Arav Sharma", age="21", marks=80)
# print(s.name, s.age, s.marks)

"""
Step 3 - Field() Rules
gt = grater than                                  lt = less than
ge = greater or equal                             le = less or equal

"""


class RuleStudent(BaseModel):
    name: str = Field(..., min_lenght=2, max_length=50)  # ... =required
    age: int = Field(..., gt=0, lt=100)  # 1 to 99
    marks: int = Field(..., gt=0, le=100)  # 0 to 100
    course: str = "Python"  # default value -> python
    phone: str | None = None  # Optional field can be empty


s = RuleStudent(name="Rohan Verma", age=21, marks=77)
print(s.name)
print(s.age)
print(s.marks)
print(s.course)
print(s.phone)


"""
Step4 - EmailSTR
Check the text really look like email.
"""


class EmailStudent(BaseModel):
    name: str
    email: EmailStr


s = EmailStudent(name="kabir sight", email="kabirsight@gmail.com")
print(s.name)
print(s.email)


"""
STEP % - Final STUDENT modle
1. Feild_validator -> our OWN custom rule.
2. computed_feild -> avalue pydantic cal for us

"""


class Student(BaseModel):
    id: str = Field(..., examples=["S002"])
    name: str = Field(..., min_length=2, max_length=50)
    age: int = Field(..., gt=0, le=100)
    course: str = Field(..., max_length=50)
    marks: int = Field(..., ge=0, le=100)
    email: EmailStr

    # Custom Rule  : NAme must contain only alphabet and spaces
    @Field_validator("name")
    @classmethod
    def check_name(cls, value):  # value="name"
        if not value.replace(" ", "").isalpha:
            raise ValueError("Name must ccontain letter and spaces")

        return value.title()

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


"""
step 6 MODEL_DUMP()
turn a model back into python dictionary (so that we can save it later)
"""

data = s.model_dump()
print(data)


"""
step 7 -Check our Real Data (student.json)
Every student in our file will go through the student model

"""
import json

with open("students.json", "r") as file:
    raw = json.load(file)

for Student_id, info in raw.item():
    s = Student(Student_id, **info)
    print(s.id, s.name, s.grade, s.email)


"""
Request BODY

Post - > data comes in the body (a json object sent with the request)

when a function argument is a pydantic model, fastAPI read it from the body and validates automatically, Bad DATA -> 422
"""


# Helper Function 1.
def load_data():
    with open("students.json", "r") as file:
        return json.load(file)


# Helper function 2.
def save_data(data):
    with open("students.json", "w") as file:
        json.dump(data, file, indent=4)  # indent=4 keeps the file readable


@app.post("/create", status_code=201)
def create_student(student: Student):
    data = load_data()
    if Student_id in data:
        raise HTTPExcepton(
            status_code=400, detail=f"student with ID '{Student_id}' already exists"
        )
    data[student.id] = student.model_dump(exclude={"id", "grade"})
    save_data(data)

    return {"message": "Student created sucessfully", "student": student}


class StudentUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=50)
    age: int | None = Field(None, gt=0, lt=100)
    course: str | None = Field(None, max_length=50)
    marks: int | None = Field(None, ge=0, le=100)
    email: EmailStr


@app.put("/update/{student_id}")
def update_student(
    student_updates: StudentUpdate,
    student_id: str = Path(
        ..., description="The ID of the students", examples=["S001"]
    ),
):
    data = load_data()
    if student_id not in data:
        raise HTTPException(
            status_code=404, detail=f"Student with ID '{student_id} not found"
        )

    # step1 : The student as it is right now.
    existing = data[studnet_id]

    # STEP2: ONLY the field the client actually sent

    update = student_updates.model_dump()

    # step3: Copy the new value on the top of one.
    for key, value in update.item():  # key=agev value = 25
        existing[key] = value  # existing [age]=25

    # Step4: Check the final student again
    student = Student(id=student_id, **existing)

    data[student_id] = studnet.model_dump(exclude=["id", "grade"])
    save_data(data)

    return {"Message": "Student Updated Successfully", "student": student}


@app.delete("/delete/{student_id}")
def delete_student(
    student_id: str = Path(..., description="The Id of the student", example=["S001"])
):
    data = load_data()

    if studdent_id not in data:
        raise HTTPException(
            status_code=404, detail=f"Student with id '{student_id}' not found"
        )

    del data[student_id]
    save_data(data)

    return {"message": f"Student {student_id} deleted successfully"}
