from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]


class Course(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    duration: int = Field(..., gt=0)
    fee: float = Field(..., ge=0)


# Lấy danh sách khóa học + tìm kiếm + lọc
@app.get("/courses")
def get_courses(
    keyword: Optional[str] = None,
    min_fee: Optional[float] = Query(None, ge=0),
    max_fee: Optional[float] = Query(None, ge=0)
):
    result = courses.copy()

    if keyword:
        keyword = keyword.lower()
        result = [
            c for c in result
            if keyword in c["name"].lower()
            or keyword in c["code"].lower()
        ]

    if min_fee is not None:
        result = [c for c in result if c["fee"] >= min_fee]

    if max_fee is not None:
        result = [c for c in result if c["fee"] <= max_fee]

    return result


# Lấy chi tiết khóa học
@app.get("/courses/{course_id}")
def get_course(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return course

    raise HTTPException(status_code=404, detail="Course not found")


# Thêm khóa học
@app.post("/courses")
def create_course(course: Course):
    for c in courses:
        if c["code"] == course.code:
            raise HTTPException(
                status_code=400,
                detail="Course code already exists"
            )

    new_course = {
        "id": max(c["id"] for c in courses) + 1 if courses else 1,
        **course.dict()
    }

    courses.append(new_course)
    return new_course


# Cập nhật khóa học
@app.put("/courses/{course_id}")
def update_course(course_id: int, updated_course: Course):
    for index, c in enumerate(courses):

        if c["id"] != course_id and c["code"] == updated_course.code:
            raise HTTPException(
                status_code=400,
                detail="Course code already exists"
            )

        if c["id"] == course_id:
            courses[index] = {
                "id": course_id,
                **updated_course.dict()
            }
            return courses[index]

    raise HTTPException(status_code=404, detail="Course not found")
# Xóa khóa học
@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    for index, course in enumerate(courses):
        if course["id"] == course_id:
            deleted = courses.pop(index)
            return {
                "message": "Course deleted successfully",
                "course": deleted
            }
    raise HTTPException(status_code=404, detail="Course not found")