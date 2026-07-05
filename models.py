from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AppNotifications(Base):
    __tablename__ = "app_notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    message = Column(String)
    is_read = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SchoolAttendance(Base):
    __tablename__ = "school_attendance"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer)
    attendance_date_dt = Column(DateTime, server_default=text_sql("now()"))
    status = Column(String)
    marked_by_user_id = Column(Integer, nullable=True)
    marked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    edited_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    note = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SchoolLeaveRequests(Base):
    __tablename__ = "school_leave_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer)
    parent_user_id = Column(Integer)
    reason = Column(String)
    start_date_dt = Column(DateTime, server_default=text_sql("now()"))
    end_date_dt = Column(DateTime, server_default=text_sql("now()"))
    status = Column(String, nullable=True)
    submitted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SchoolStudents(Base):
    __tablename__ = "school_students"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    roll_number = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)
    class_grade = Column(String)
    section_division = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    full_name = Column(String)
    mobile_number = Column(String, nullable=True)
    role = Column(String)
    language_preference = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


