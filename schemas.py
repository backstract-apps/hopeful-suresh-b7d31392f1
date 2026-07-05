from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AppNotifications(BaseModel):
    user_id: int
    message: str
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadAppNotifications(BaseModel):
    user_id: int
    message: str
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SchoolAttendance(BaseModel):
    student_id: int
    attendance_date_dt: Any
    status: str
    marked_by_user_id: Optional[Union[int, float]]=None
    marked_at_dt: Optional[Any]=None
    edited_at_dt: Optional[Any]=None
    note: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSchoolAttendance(BaseModel):
    student_id: int
    attendance_date_dt: Any
    status: str
    marked_by_user_id: Optional[Union[int, float]]=None
    marked_at_dt: Optional[Any]=None
    edited_at_dt: Optional[Any]=None
    note: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SchoolLeaveRequests(BaseModel):
    student_id: int
    parent_user_id: int
    reason: str
    start_date_dt: Any
    end_date_dt: Any
    status: Optional[str]=None
    submitted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSchoolLeaveRequests(BaseModel):
    student_id: int
    parent_user_id: int
    reason: str
    start_date_dt: Any
    end_date_dt: Any
    status: Optional[str]=None
    submitted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SchoolStudents(BaseModel):
    user_id: Optional[Union[int, float]]=None
    roll_number: Optional[str]=None
    photo_url: Optional[str]=None
    class_grade: str
    section_division: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSchoolStudents(BaseModel):
    user_id: Optional[Union[int, float]]=None
    roll_number: Optional[str]=None
    photo_url: Optional[str]=None
    class_grade: str
    section_division: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: str
    mobile_number: Optional[str]=None
    role: str
    language_preference: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: str
    mobile_number: Optional[str]=None
    role: str
    language_preference: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostSchoolAttendance(BaseModel):
    student_id: Union[int, float] = Field(...)
    attendance_date_dt: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    marked_by_user_id: Optional[Union[int, float]]=None
    marked_at_dt: Optional[str]=None
    edited_at_dt: Optional[str]=None
    note: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSchoolAttendanceId(BaseModel):
    id: str = Field(..., max_length=100)
    student_id: Union[int, float] = Field(...)
    attendance_date_dt: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    marked_by_user_id: Optional[Union[int, float]]=None
    marked_at_dt: Optional[str]=None
    edited_at_dt: Optional[str]=None
    note: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSchoolLeaveRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    student_id: Union[int, float] = Field(...)
    parent_user_id: Union[int, float] = Field(...)
    reason: str = Field(..., max_length=100)
    start_date_dt: str = Field(..., max_length=100)
    end_date_dt: str = Field(..., max_length=100)
    status: Optional[str]=None
    submitted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSchoolStudents(BaseModel):
    user_id: Optional[Union[int, float]]=None
    roll_number: Optional[str]=None
    photo_url: Optional[str]=None
    class_grade: str = Field(..., max_length=10)
    section_division: str = Field(..., max_length=10)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutSchoolStudentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    roll_number: Optional[str]=None
    photo_url: Optional[str]=None
    class_grade: str = Field(..., max_length=10)
    section_division: str = Field(..., max_length=10)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAppNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    message: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAppNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    message: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSchoolLeaveRequests(BaseModel):
    student_id: Union[int, float] = Field(...)
    parent_user_id: Union[int, float] = Field(...)
    reason: str = Field(..., max_length=100)
    start_date_dt: str = Field(..., max_length=100)
    end_date_dt: str = Field(..., max_length=100)
    status: Optional[str]=None
    submitted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=255)
    mobile_number: Optional[str]=None
    role: str = Field(..., max_length=20)
    language_preference: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=255)
    mobile_number: Optional[str]=None
    role: str = Field(..., max_length=20)
    language_preference: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSchoolAttendanceIdQueryParams(BaseModel):
    """Query parameter validation for get_school_attendance_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSchoolLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_school_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSchoolStudentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_school_students_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSchoolAttendanceIdQueryParams(BaseModel):
    """Query parameter validation for delete_school_attendance_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAppNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_app_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSchoolStudentsIdQueryParams(BaseModel):
    """Query parameter validation for get_school_students_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSchoolLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_school_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAppNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_app_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
