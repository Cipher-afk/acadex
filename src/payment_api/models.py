from pydantic import BaseModel,ConfigDict
from typing import List
from .db_models import User,Level,GradePointAverage,Course


class InitPayment(BaseModel):
    user_id: str
    password: str | None = None
    telegram_id: str|None = None
    level: int
    referrer: str | None = None
    type: str | None = None
    university: str | None = None


class MarketerModel(BaseModel):
    telegram_id: str
    username: str
    university: str
    password: str

class UserResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id:str
    university:str|None
    is_paid:bool
    referrer:str|None

class MarketerResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    username:str
    university:str|None
    referred_users:List[User]

class StudentInputModel(BaseModel):
    student_name:str
    matric_number:str
    email:str
    phone_number:str
    university_name:str
    faculty_name:str
    department_name:str
    state_of_origin:str

class CourseInputModel(BaseModel):
    course_name:str
    course_description:str
    credit_unit:int

class StudentDataResponseModel(StudentInputModel):
    levels:List["Level"]
    courses:List["Course"]
    grade_points:List["GradePointAverage"]


