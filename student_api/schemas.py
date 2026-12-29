
from pydantic import BaseModel, EmailStr


# Student Schema
class StudentCreate(BaseModel):
    name: str
    age: int
    email: str


# User Registration Schema
class UserCreate(BaseModel):
    email: EmailStr
    password: str


# User Response Schema
class UserResponse(BaseModel):
    id: int
    email: EmailStr

    class Config:
        from_attributes = True


# JWT Token Schema
class Token(BaseModel):
    access_token: str
    token_type: str

