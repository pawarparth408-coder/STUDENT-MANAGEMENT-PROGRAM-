from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm

from database import engine, get_db
from models import Base, Student, User
from schemas import UserCreate, UserResponse, Token

from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)


# CREATE DATABASE TABLES
Base.metadata.create_all(bind=engine)


# CREATE FASTAPI APPLICATION
app = FastAPI(
    title="Student Management API",
    description="Student API with JWT Authentication",
    version="1.0.0"
)


# HOME API
@app.get("/")
def home():
    return {"message": "Student Management API is running"}


# 1. USER REGISTRATION
@app.post("/register", response_model=UserResponse)
def register(
    user: UserCreate,
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_user = User(
        email=user.email,
        hashed_password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# 2. USER LOGIN
@app.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == form_data.username
    ).first()

    if not user or not verify_password(
        form_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# 3. ADD STUDENT - PROTECTED
@app.post("/students")
def add_student(
    name: str,
    age: int,
    email: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    student = Student(
        name=name,
        age=age,
        email=email
    )

    db.add(student)
    db.commit()
    db.refresh(student)

    return student


# 4. GET ALL STUDENTS - PROTECTED
@app.get("/students")
def get_students(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return db.query(Student).all()


# 5. GET STUDENT BY ID - PROTECTED
@app.get("/students/{student_id}")
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student


# 6. DELETE STUDENT - PROTECTED
@app.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    db.delete(student)
    db.commit()

    return {
        "message": "Student deleted successfully"
    }

