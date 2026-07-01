from fastapi import FastAPI, HTTPException, Query, Path
from pydantic import BaseModel, Field
from typing import List, Optional

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

def get_student_by_id(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return student
    return None

def is_code_exists(code: str, exclude_id: int = None):
    for student in students:
        if student["code"].lower() == code.lower() and student["id"] != exclude_id:
            return True
    return False

class StudentBase(BaseModel):
    code: str = Field(...)
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)

class StudentResponse(StudentBase):
    id: int

@app.post("/students", response_model=StudentResponse, status_code=201)
def create_student(student: StudentBase):
    if is_code_exists(student.code):
        raise HTTPException(status_code=400, detail="Code already exists.")
    
    new_id = max([s["id"] for s in students], default=0) + 1
    new_student = student.dict()
    new_student["id"] = new_id
    students.append(new_student)
    
    return new_student

@app.get("/students", response_model=List[StudentResponse])
def get_students(
    keyword: Optional[str] = Query(None),
    min_age: Optional[int] = Query(None, gt=0),
    max_age: Optional[int] = Query(None, gt=0)
):
    result = students

    if keyword:
        kw = keyword.lower()
        result = [
            s for s in result 
            if kw in s["name"].lower() or kw in s["code"].lower() or kw in s["email"].lower()
        ]
    
    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]
        
    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]

    return result

@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student_detail(student_id: int = Path(...)):
    student = get_student_by_id(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")
    return student

@app.put("/students/{student_id}", response_model=StudentResponse)
def update_student(student_data: StudentBase, student_id: int = Path(...)):
    student = get_student_by_id(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")
    
    if is_code_exists(student_data.code, exclude_id=student_id):
        raise HTTPException(status_code=400, detail="Code already exists for another student.")
    
    student.update(student_data.dict())
    return student

@app.delete("/students/{student_id}")
def delete_student(student_id: int = Path(...)):
    student = get_student_by_id(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")
    
    students.remove(student)
    return {"message": "Student deleted successfully."}
