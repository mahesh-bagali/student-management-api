
import asyncio
import hashlib
import json
from io import BytesIO
from typing import Literal

import cloudinary.uploader
import cloudinary_config

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    BackgroundTasks,
    Query,
    UploadFile,
    File,
)
from fastapi.encoders import jsonable_encoder
from sqlmodel import Session, select

from database import Student, Course, StudentCourse, get_session
from schemas import StudentCreate
from exceptions import StudentNotFoundError
from redis_client import redis_client


router = APIRouter(prefix="/students", tags=["Students"])

CACHE_TTL = 60
STUDENT_LIST_CACHE_PREFIX = "student_api:students:list:"
STUDENT_CACHE_PREFIX = "student_api:student:"


def log_student_created(student_id: int):
    print(f"Student {student_id} was created")


def invalidate_student_cache(student_id: int | None = None):
    """Delete student list caches and, when supplied, one student's cache."""

    # Delete only this application's student-list cache keys.
    for key in redis_client.scan_iter(
        match=f"{STUDENT_LIST_CACHE_PREFIX}*"
    ):
        redis_client.delete(key)

    # Delete the individual student's cache when applicable.
    if student_id is not None:
        redis_client.delete(f"{STUDENT_CACHE_PREFIX}{student_id}")

    print("Student cache invalidated")


@router.post("/")
def create_student(
    student_data: StudentCreate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
):
    student = Student(**student_data.model_dump())
    session.add(student)
    session.commit()
    session.refresh(student)

    invalidate_student_cache()

    background_tasks.add_task(log_student_created, student.id)
    return student


@router.get("/")
def get_students(
    course: str | None = None,
    search: str | None = None,
    sort_by: Literal["id", "name", "age", "course"] = "id",
    order: Literal["asc", "desc"] = "asc",
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    session: Session = Depends(get_session),
):
    cache_parameters = {
        "course": course,
        "search": search,
        "sort_by": sort_by,
        "order": order,
        "skip": skip,
        "limit": limit,
    }

    parameters_json = json.dumps(cache_parameters, sort_keys=True)
    parameters_hash = hashlib.sha256(
        parameters_json.encode()
    ).hexdigest()

    cache_key = f"{STUDENT_LIST_CACHE_PREFIX}{parameters_hash}"

    cached_students = redis_client.get(cache_key)

    if cached_students:
        print("Student list cache: HIT")
        return json.loads(cached_students)

    print("Student list cache: MISS")

    statement = select(Student)

    if course:
        student_ids = (
            select(StudentCourse.student_id)
            .join(Course, StudentCourse.course_id == Course.id)
            .where(Course.name.ilike(f"%{course}%"))
        )
        statement = statement.where(Student.id.in_(student_ids))

    if search:
        statement = statement.where(Student.name.ilike(f"%{search}%"))

    course_sort = (
        select(Course.name)
        .join(StudentCourse, StudentCourse.course_id == Course.id)
        .where(StudentCourse.student_id == Student.id)
        .order_by(Course.name.asc())
        .limit(1)
        .correlate(Student)
        .scalar_subquery()
    )

    sort_columns = {
        "id": Student.id,
        "name": Student.name,
        "age": Student.age,
        "course": course_sort,
    }

    sort_column = sort_columns[sort_by]

    if order == "desc":
        statement = statement.order_by(sort_column.desc())
    else:
        statement = statement.order_by(sort_column.asc())

    statement = statement.offset(skip).limit(limit)

    students = session.exec(statement).all()
    students_data = jsonable_encoder(students)

    redis_client.setex(
        cache_key,
        CACHE_TTL,
        json.dumps(students_data),
    )

    return students_data


@router.get("/{student_id}")
def get_student(
    student_id: int,
    session: Session = Depends(get_session),
):
    cache_key = f"{STUDENT_CACHE_PREFIX}{student_id}"

    cached_student = redis_client.get(cache_key)

    if cached_student:
        print(f"Student {student_id} cache: HIT")
        return json.loads(cached_student)

    print(f"Student {student_id} cache: MISS")

    student = session.get(Student, student_id)

    if student is None:
        raise StudentNotFoundError(student_id)

    student_data = jsonable_encoder(student)

    redis_client.setex(
        cache_key,
        CACHE_TTL,
        json.dumps(student_data),
    )

    return student_data


@router.put("/{student_id}")
def update_student(
    student_id: int,
    updated_student: Student,
    session: Session = Depends(get_session),
):
    student = session.get(Student, student_id)

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    student.name = updated_student.name
    student.age = updated_student.age
    student.profile_photo = updated_student.profile_photo

    session.add(student)
    session.commit()
    session.refresh(student)

    invalidate_student_cache(student_id)

    return student


@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    session: Session = Depends(get_session),
):
    student = session.get(Student, student_id)

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    session.delete(student)
    session.commit()

    invalidate_student_cache(student_id)

    return {"message": "Student deleted successfully"}


@router.post("/{student_id}/photo")
async def upload_student_photo(
    student_id: int,
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
):
    student = session.get(Student, student_id)

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    allowed_types = ["image/jpeg", "image/png", "image/webp"]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPEG, PNG, and WebP images are allowed",
        )

    contents = await file.read()

    if len(contents) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 5 MB",
        )

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty",
        )

    try:
        result = await asyncio.to_thread(
            cloudinary.uploader.upload,
            BytesIO(contents),
            folder="student_profiles",
            resource_type="image",
        )

        student.profile_photo = result["secure_url"]
        session.add(student)
        session.commit()
        session.refresh(student)

        invalidate_student_cache(student_id)

        return {
            "message": "Student photo uploaded successfully",
            "student_id": student.id,
            "photo_url": student.profile_photo,
        }

    except Exception:
        session.rollback()
        raise HTTPException(
            status_code=502,
            detail="Photo upload failed. Please try again.",
        )

    finally:
        await file.close()
