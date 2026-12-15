from sqlmodel import (
    SQLModel,
    Field,
    Column,
    String,
    BOOLEAN,
    text,
    DateTime,
    Relationship,
)
from sqlalchemy import Index
from datetime import date
import sqlalchemy.dialects.postgresql as pg
from typing import Optional, List
from uuid import uuid4,UUID


class User(SQLModel, table=True):
    __tablename__ = "users"
    __table_args__ = (
        # A portal account has at most ONE non-WhatsApp (Telegram / unlinked) row, plus any
        # number of WhatsApp rows ("wa:<phone>", each already unique via telegram_id).
        Index(
            "uq_users_user_id_non_whatsapp",
            "user_id",
            unique=True,
            postgresql_where=text("telegram_id IS NULL OR telegram_id NOT LIKE 'wa:%'"),
        ),
    )
    # Stored as text: migration 64322d78c780 converts this column to VARCHAR, and a
    # str value binds correctly against either a VARCHAR or a UUID column.
    user_uid: UUID = Field(default_factory=uuid4,
        sa_column=Column(pg.UUID, nullable=False, primary_key=True),
    )
    telegram_id: str|None = Field(
        sa_column=Column(pg.VARCHAR, nullable=True, unique=True, server_default=None)
    )
    # Not globally unique: one portal account can have a Telegram row AND WhatsApp rows
    # (subscriptions are synced across them). See uq_users_user_id_non_whatsapp above.
    user_id: str = Field(sa_column=Column(pg.VARCHAR, index=True, nullable=False))
    university: str = Field(
        sa_column=Column(pg.VARCHAR, server_default=None, nullable=True)
    )
    password: str = Field(
        sa_column=Column(pg.VARCHAR, nullable=True, server_default=None)
    )
    is_paid: bool = Field(sa_column=Column(pg.BOOLEAN, server_default=text("False")))
    level: int
    referrer: Optional[str] = Field(foreign_key="marketer.username", nullable=True)
    expiry: Optional[date] = Field(
        sa_column=Column(pg.DATE, nullable=True, server_default=None)
    )
    marketer: "Marketer" = Relationship(
        back_populates="users", sa_relationship_kwargs={"lazy": "selectin"}
    )


class Marketer(SQLModel, table=True):
    __tablename__ = "marketer"
    telegram_id: str = Field(
        sa_column=Column(pg.VARCHAR, nullable=False, primary_key=True)
    )
    username: str = Field(sa_column=Column(pg.VARCHAR, nullable=False, unique=True))
    password: str
    university: str = Field(sa_column=Column(pg.VARCHAR, server_default="FUO"))
    amount_paid: int = Field(default=0)
    subscribed: bool = Field(default=False)
    barred: bool = Field(sa_column=Column(pg.BOOLEAN, server_default=text("False")))
    users: List[User] = Relationship(
        back_populates="marketer", sa_relationship_kwargs={"lazy": "selectin"}
    )

class University(SQLModel,table=True):
    __tablename__ = "university"
    university_id:UUID = Field(default_factory=uuid4,sa_column=Column(pg.UUID,nullable=False,primary_key=True))
    university_name:str
    students:List["Student"] = Relationship(back_populates="university",sa_relationship_kwargs={"lazy":"selectin"})

class Faculty(SQLModel,table=True):
    __tablename__ = "faculty"
    faculty_id:UUID = Field(default_factory=uuid4,sa_column=Column(pg.UUID,nullable=False,primary_key=True))
    faculty_name:str
    university_id:UUID = Field(foreign_key="university.university_id")
    students:List["Student"] = Relationship(back_populates="faculty",sa_relationship_kwargs={"lazy":"selectin"})

class Department(SQLModel,table=True):
    __tablename__ = "department"
    department_id:UUID = Field(default_factory=uuid4,sa_column=Column(pg.UUID,nullable=False,primary_key=True))
    department_name:str
    university_id:UUID = Field(foreign_key="university.university_id")
    faculty_id:UUID = Field(foreign_key="faculty.faculty_id")
    students:List["Student"] = Relationship(back_populates="department",sa_relationship_kwargs={"lazy":"selectin"})

class Student(SQLModel,table=True):
    __tablename__ = "student"
    student_id:UUID = Field(default_factory=uuid4,sa_column=Column(pg.UUID,nullable=False,primary_key=True))
    student_name:str
    matric_number:str
    email:str = Field(sa_column=Column(pg.VARCHAR,unique=True))
    phone_number:Optional[str] = Field(default=None,sa_column=Column(pg.VARCHAR,nullable=True))
    state_of_origin:Optional[str] = Field(default=None,sa_column=Column(pg.VARCHAR,nullable=True))
    university_id:UUID = Field(foreign_key="university.university_id")
    faculty_id:UUID = Field(foreign_key="faculty.faculty_id")
    department_id:UUID = Field(foreign_key="department.department_id")
    university:"University" = Relationship(back_populates="students",sa_relationship_kwargs={"lazy":"selectin"})
    faculty:"Faculty" = Relationship(back_populates="students",sa_relationship_kwargs={"lazy":"selectin"})
    department:"Department" = Relationship(back_populates="students",sa_relationship_kwargs={"lazy":"selectin"})
    levels:List["Level"] = Relationship(back_populates="student",sa_relationship_kwargs={"lazy":"selectin"})
    courses:List["Course"] = Relationship(back_populates="student",sa_relationship_kwargs={"lazy":"selectin"})
    grade_points:List["GradePointAverage"] = Relationship(back_populates="student",sa_relationship_kwargs={"lazy":"selectin"})

class Level(SQLModel,table=True):
    __tablename__ = "level"
    level_id:UUID = Field(default_factory=uuid4,sa_column=Column(pg.UUID,nullable=False,primary_key=True))
    current_level:str
    student_id:UUID = Field(foreign_key="student.student_id")
    student:"Student" = Relationship(back_populates="levels",sa_relationship_kwargs={"lazy":"selectin"})

class Grade(SQLModel,table=True):
    __tablename__ = "grade"
    grade_id:UUID = Field(default_factory=uuid4,sa_column=Column(pg.UUID,nullable=False,primary_key=True))
    grade:str
    grade_unit:int
    student_id:UUID = Field(foreign_key="student.student_id")
    level_id:UUID = Field(foreign_key="level.level_id")

class GradePointAverage(SQLModel,table=True):
    __tablename__ = "gradePoint"
    point_id:UUID = Field(default_factory=uuid4,sa_column=Column(pg.UUID,nullable=False,primary_key=True))
    student_id:UUID = Field(foreign_key="student.student_id")
    level_id:UUID = Field(foreign_key="level.level_id")
    course_id:UUID = Field(foreign_key="course.course_id")
    gpa:float
    cgpa:float
    student:"Student" = Relationship(back_populates="grade_points",sa_relationship_kwargs={"lazy":"selectin"})

class Course(SQLModel,table=True):
    __tablename__ = "course"
    course_id:UUID = Field(default_factory=uuid4,sa_column=Column(pg.UUID,nullable=False,primary_key=True))
    course_name:str
    course_description:str
    credit_unit:int
    student_id:UUID = Field(foreign_key="student.student_id")
    level_id:UUID = Field(foreign_key="level.level_id",)
    semester_id:UUID = Field(foreign_key="semester.semester_id")
    grade_id:Optional[UUID] = Field(foreign_key="grade.grade_id",default=None,nullable=True)
    student:"Student" = Relationship(back_populates="courses",sa_relationship_kwargs={"lazy":"selectin"})

class Session(SQLModel,table=True):
    __tablename__ = "session"
    session_id:UUID = Field(default_factory=uuid4,sa_column=Column(pg.UUID,nullable=False,primary_key=True))
    session:str
    level_id:UUID = Field(foreign_key="level.level_id")

class Semester(SQLModel,table=True):
    __tablename__ = "semester"
    semester_id:UUID = Field(default_factory=uuid4,sa_column=Column(pg.UUID,nullable=False,primary_key=True))
    semester:int
    session_id:UUID = Field(foreign_key="session.session_id")

