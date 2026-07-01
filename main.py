from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="API Quản lý Học viên")

students = [
    {
        "id": 1,
        "code": "SV001",
        "name": "Nguyen Van A",
        "email": "a@gmail.com",
        "age": 20,
    },
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18},
]


class StudentBase(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    email: str = Field(min_length=1)
    age: int = Field(gt=0)


class StudentUpdate(BaseModel):
    code: str | None = Field(None, min_length=1)
    name: str | None = Field(None, min_length=1)
    email: str | None = Field(None, min_length=1)
    age: int | None = Field(None, gt=0)


class StudentResponse(StudentBase):
    id: int


@app.post("/students", response_model=StudentResponse, status_code=201)
def create_student(student: StudentBase):
    if any(s["code"] == student.code for s in students):
        raise HTTPException(status_code=400, detail="Student code already exists.")

    new_id = max((s["id"] for s in students), default=0) + 1
    new_student = student.model_dump()
    new_student["id"] = new_id

    students.append(new_student)
    return new_student


@app.get("/students", response_model=list[StudentResponse])
def get_students(
    keyword: str | None = Query(None),
    min_age: int | None = Query(None),
    max_age: int | None = Query(None),
):
    result = students

    if keyword:
        kw = keyword.lower()
        result = [
            s
            for s in result
            if kw in s["code"].lower()
            or kw in s["name"].lower()
            or kw in s["email"].lower()
        ]

    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]

    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]

    return result


@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student_detail(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return student
    raise HTTPException(status_code=404, detail="Student not found.")


@app.put("/students/{student_id}", response_model=StudentResponse)
def update_student(student_id: int, student_update: StudentUpdate):
    for index, student in enumerate(students):
        if student["id"] == student_id:
            if student_update.code and student_update.code != student["code"]:
                if any(s["code"] == student_update.code for s in students):
                    raise HTTPException(
                        status_code=400, detail="Student code already exists."
                    )

            update_data = student_update.model_dump(exclude_unset=True)
            students[index].update(update_data)
            return students[index]

    raise HTTPException(status_code=404, detail="Student not found.")


@app.delete("/students/{student_id}", status_code=204)
def delete_student(student_id: int):
    for index, student in enumerate(students):
        if student["id"] == student_id:
            students.pop(index)
            return
    raise HTTPException(status_code=404, detail="Student not found.")
