from fastapi import FastAPI, status, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI()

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

@app.get("/students/filter" , status_code= 200)
def filter_student(
    keyword: str | None = None,
    min_age: int | None = Query(None, gt=0),
    max_age: int | None = Query(None, ge=0),
):
    result = students
    if keyword:
        result = [
            v
            for v in students
            if keyword.lower() in v["name"].lower()
            or keyword.lower() in v["code"].lower()
            or keyword.lower() in v["email"].lower()
        ]
    if min_age is not None: 
        result = [v for v in result if v['age'] >= min_age]
        
    if max_age is not None: 
            result = [v for v in result if v['age'] <= max_age]
            
    return {
        "message" : "kết quả tìm kiếm" , 
        'data' : result
    }


@app.get("/students", description="Lấy toàn bộ sinh viên")
def show_student():
    return students


@app.get("/students/{student_id}", status_code=200)
def get_detail_student(student_id: int):
    find = next((v for v in students if v["id"] == student_id), None)
    if find:
        return {"message": "--- kết quả tìm kiếm ---", "data": find}
    else:
        raise HTTPException(status_code=404, detail="Không có id tương ứng")


class student_format(BaseModel):
    code: str = Field(...)
    name: str = Field(...)
    email: str = Field(...)
    age: int = Field(..., gt=0)


@app.post("/students")
def create_student(new_student: student_format):
    duplicate_code = next(
        (v for v in students if v["code"].lower() == new_student.code.lower()), None
    )
    if duplicate_code:
        raise HTTPException(status_code=404, detail="Code đã tồn tại")

    student = {
        "id": max(v["id"] for v in students) + 1 if students else 1,
        **new_student.model_dump(),
    }

    students.append(student)

    return {"message": "Thêm mới thành công", "data": student}


@app.put("/students/{student_id}")
def update_student(student_id: int, update_student: student_format):
    find = next((v for v in students if v["id"] == student_id), None)
    if find is None:
        raise HTTPException(
            status_code=404, detail="Không tìm thấy sinh viên để câp nhật"
        )

    duplicate_code = next(
        (
            v
            for v in students
            if v["code"].lower() == update_student.code.lower()
            and v["id"] != student_id
        ),
        None,
    )
    if duplicate_code:
        raise HTTPException(status_code=404, detail="Code đã tồn tại")

    find.update(update_student.model_dump())

    return {"message": "Cập nhật thành công", "data": find}


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    find = next((v for v in students if v["id"] == student_id), None)
    if find is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy sinh viên để xóa")

    students.remove(find)
    return {"message": "Xóa thành công"}


