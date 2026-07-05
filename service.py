from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_school_attendance(
    request: Request,
    db: Session,
):

    query = db.query(models.SchoolAttendance)

    school_attendance_all = query.all()
    school_attendance_all = (
        [new_data.to_dict() for new_data in school_attendance_all]
        if school_attendance_all
        else school_attendance_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"school_attendance_all": school_attendance_all},
    }
    return res


async def get_school_attendance_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SchoolAttendance)
    query = query.filter(and_(models.SchoolAttendance.id == id))

    school_attendance_one = query.first()

    school_attendance_one = (
        (
            school_attendance_one.to_dict()
            if hasattr(school_attendance_one, "to_dict")
            else vars(school_attendance_one)
        )
        if school_attendance_one
        else school_attendance_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"school_attendance_one": school_attendance_one},
    }
    return res


async def post_school_attendance(
    request: Request,
    db: Session,
    raw_data: schemas.PostSchoolAttendance,
):
    student_id: Union[int, float] = raw_data.student_id
    attendance_date_dt: str = convert_to_datetime(raw_data.attendance_date_dt)
    status: str = raw_data.status
    marked_by_user_id: Union[int, float] = raw_data.marked_by_user_id
    marked_at_dt: str = convert_to_datetime(raw_data.marked_at_dt)
    edited_at_dt: str = convert_to_datetime(raw_data.edited_at_dt)
    note: str = raw_data.note
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "note": note,
        "status": status,
        "student_id": student_id,
        "edited_at_dt": edited_at_dt,
        "marked_at_dt": marked_at_dt,
        "created_at_dt": created_at_dt,
        "marked_by_user_id": marked_by_user_id,
        "attendance_date_dt": attendance_date_dt,
    }
    new_school_attendance = models.SchoolAttendance(**record_to_be_added)
    db.add(new_school_attendance)
    db.commit()
    db.refresh(new_school_attendance)
    school_attendance_inserted_record = new_school_attendance.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "school_attendance_inserted_record": school_attendance_inserted_record
        },
    }
    return res


async def put_school_attendance_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSchoolAttendanceId,
):
    id: str = raw_data.id
    student_id: Union[int, float] = raw_data.student_id
    attendance_date_dt: str = convert_to_datetime(raw_data.attendance_date_dt)
    status: str = raw_data.status
    marked_by_user_id: Union[int, float] = raw_data.marked_by_user_id
    marked_at_dt: str = convert_to_datetime(raw_data.marked_at_dt)
    edited_at_dt: str = convert_to_datetime(raw_data.edited_at_dt)
    note: str = raw_data.note
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SchoolAttendance)
    query = query.filter(and_(models.SchoolAttendance.id == id))
    school_attendance_edited_record = query.first()

    if school_attendance_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "status": status,
            "student_id": student_id,
            "edited_at_dt": edited_at_dt,
            "marked_at_dt": marked_at_dt,
            "created_at_dt": created_at_dt,
            "marked_by_user_id": marked_by_user_id,
            "attendance_date_dt": attendance_date_dt,
        }.items():
            setattr(school_attendance_edited_record, key, value)

        db.commit()

        db.refresh(school_attendance_edited_record)

        school_attendance_edited_record = (
            school_attendance_edited_record.to_dict()
            if hasattr(school_attendance_edited_record, "to_dict")
            else vars(school_attendance_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"school_attendance_edited_record": school_attendance_edited_record},
    }
    return res


async def put_school_leave_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSchoolLeaveRequestsId,
):
    id: str = raw_data.id
    student_id: Union[int, float] = raw_data.student_id
    parent_user_id: Union[int, float] = raw_data.parent_user_id
    reason: str = raw_data.reason
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    status: str = raw_data.status
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SchoolLeaveRequests)
    query = query.filter(and_(models.SchoolLeaveRequests.id == id))
    school_leave_requests_edited_record = query.first()

    if school_leave_requests_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "status": status,
            "student_id": student_id,
            "end_date_dt": end_date_dt,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
            "parent_user_id": parent_user_id,
            "submitted_at_dt": submitted_at_dt,
        }.items():
            setattr(school_leave_requests_edited_record, key, value)

        db.commit()

        db.refresh(school_leave_requests_edited_record)

        school_leave_requests_edited_record = (
            school_leave_requests_edited_record.to_dict()
            if hasattr(school_leave_requests_edited_record, "to_dict")
            else vars(school_leave_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "school_leave_requests_edited_record": school_leave_requests_edited_record
        },
    }
    return res


async def post_school_students(
    request: Request,
    db: Session,
    raw_data: schemas.PostSchoolStudents,
):
    user_id: Union[int, float] = raw_data.user_id
    roll_number: str = raw_data.roll_number
    photo_url: str = raw_data.photo_url
    class_grade: str = raw_data.class_grade
    section_division: str = raw_data.section_division
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "photo_url": photo_url,
        "class_grade": class_grade,
        "roll_number": roll_number,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "section_division": section_division,
    }
    new_school_students = models.SchoolStudents(**record_to_be_added)
    db.add(new_school_students)
    db.commit()
    db.refresh(new_school_students)
    school_students_inserted_record = new_school_students.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"school_students_inserted_record": school_students_inserted_record},
    }
    return res


async def delete_school_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SchoolLeaveRequests)
    query = query.filter(and_(models.SchoolLeaveRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        school_leave_requests_deleted = record_to_delete.to_dict()
    else:
        school_leave_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"school_leave_requests_deleted": school_leave_requests_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_school_students_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SchoolStudents)
    query = query.filter(and_(models.SchoolStudents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        school_students_deleted = record_to_delete.to_dict()
    else:
        school_students_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"school_students_deleted": school_students_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """9sxn4LrX_w2iWTKJUkpjpW_MOc_5SmtKivGD6oeYh9A="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def delete_school_attendance_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SchoolAttendance)
    query = query.filter(and_(models.SchoolAttendance.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        school_attendance_deleted = record_to_delete.to_dict()
    else:
        school_attendance_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"school_attendance_deleted": school_attendance_deleted},
    }
    return res


async def put_school_students_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSchoolStudentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    roll_number: str = raw_data.roll_number
    photo_url: str = raw_data.photo_url
    class_grade: str = raw_data.class_grade
    section_division: str = raw_data.section_division
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SchoolStudents)
    query = query.filter(and_(models.SchoolStudents.id == id))
    school_students_edited_record = query.first()

    if school_students_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "photo_url": photo_url,
            "class_grade": class_grade,
            "roll_number": roll_number,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "section_division": section_division,
        }.items():
            setattr(school_students_edited_record, key, value)

        db.commit()

        db.refresh(school_students_edited_record)

        school_students_edited_record = (
            school_students_edited_record.to_dict()
            if hasattr(school_students_edited_record, "to_dict")
            else vars(school_students_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"school_students_edited_record": school_students_edited_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJjc2JhcmFkNzNAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiMDYwN2I4ZTllZDI0NDNmODhhYjZkNmMwZGY5YzQ5ODkiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiQ3NiYXJhZCIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4Mzg1NTEwMiwgImV4cGlyeV90aW1lIjogMTc4Mzg1NTEwMn09jOAWMJ2tnSDDXDEVc8_Hri-vGQAkXqcxmCZhgfIAzAAjufHG6qupIdMpJ6sGNPF6Ios5EFEWu5BAhHSdNb8K",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_17f66288afda40a2be85918ed5843480",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_app_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.AppNotifications)

    app_notifications_all = query.all()
    app_notifications_all = (
        [new_data.to_dict() for new_data in app_notifications_all]
        if app_notifications_all
        else app_notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_notifications_all": app_notifications_all},
    }
    return res


async def get_app_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppNotifications)
    query = query.filter(and_(models.AppNotifications.id == id))

    app_notifications_one = query.first()

    app_notifications_one = (
        (
            app_notifications_one.to_dict()
            if hasattr(app_notifications_one, "to_dict")
            else vars(app_notifications_one)
        )
        if app_notifications_one
        else app_notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_notifications_one": app_notifications_one},
    }
    return res


async def post_app_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostAppNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "message": message,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_app_notifications = models.AppNotifications(**record_to_be_added)
    db.add(new_app_notifications)
    db.commit()
    db.refresh(new_app_notifications)
    app_notifications_inserted_record = new_app_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "app_notifications_inserted_record": app_notifications_inserted_record
        },
    }
    return res


async def put_app_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAppNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AppNotifications)
    query = query.filter(and_(models.AppNotifications.id == id))
    app_notifications_edited_record = query.first()

    if app_notifications_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "message": message,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(app_notifications_edited_record, key, value)

        db.commit()

        db.refresh(app_notifications_edited_record)

        app_notifications_edited_record = (
            app_notifications_edited_record.to_dict()
            if hasattr(app_notifications_edited_record, "to_dict")
            else vars(app_notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_notifications_edited_record": app_notifications_edited_record},
    }
    return res


async def get_school_students(
    request: Request,
    db: Session,
):

    query = db.query(models.SchoolStudents)

    school_students_all = query.all()
    school_students_all = (
        [new_data.to_dict() for new_data in school_students_all]
        if school_students_all
        else school_students_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"school_students_all": school_students_all},
    }
    return res


async def get_school_students_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SchoolStudents)
    query = query.filter(and_(models.SchoolStudents.id == id))

    school_students_one = query.first()

    school_students_one = (
        (
            school_students_one.to_dict()
            if hasattr(school_students_one, "to_dict")
            else vars(school_students_one)
        )
        if school_students_one
        else school_students_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"school_students_one": school_students_one},
    }
    return res


async def get_school_leave_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.SchoolLeaveRequests)

    school_leave_requests_all = query.all()
    school_leave_requests_all = (
        [new_data.to_dict() for new_data in school_leave_requests_all]
        if school_leave_requests_all
        else school_leave_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"school_leave_requests_all": school_leave_requests_all},
    }
    return res


async def get_school_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SchoolLeaveRequests)
    query = query.filter(and_(models.SchoolLeaveRequests.id == id))

    school_leave_requests_one = query.first()

    school_leave_requests_one = (
        (
            school_leave_requests_one.to_dict()
            if hasattr(school_leave_requests_one, "to_dict")
            else vars(school_leave_requests_one)
        )
        if school_leave_requests_one
        else school_leave_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"school_leave_requests_one": school_leave_requests_one},
    }
    return res


async def post_school_leave_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostSchoolLeaveRequests,
):
    student_id: Union[int, float] = raw_data.student_id
    parent_user_id: Union[int, float] = raw_data.parent_user_id
    reason: str = raw_data.reason
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    status: str = raw_data.status
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "reason": reason,
        "status": status,
        "student_id": student_id,
        "end_date_dt": end_date_dt,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
        "parent_user_id": parent_user_id,
        "submitted_at_dt": submitted_at_dt,
    }
    new_school_leave_requests = models.SchoolLeaveRequests(**record_to_be_added)
    db.add(new_school_leave_requests)
    db.commit()
    db.refresh(new_school_leave_requests)
    school_leave_requests_inserted_record = new_school_leave_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "school_leave_requests_inserted_record": school_leave_requests_inserted_record
        },
    }
    return res


async def delete_app_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppNotifications)
    query = query.filter(and_(models.AppNotifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        app_notifications_deleted = record_to_delete.to_dict()
    else:
        app_notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_notifications_deleted": app_notifications_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """9sxn4LrX_w2iWTKJUkpjpW_MOc_5SmtKivGD6oeYh9A=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    mobile_number: str = raw_data.mobile_number
    role: str = raw_data.role
    language_preference: str = raw_data.language_preference
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "full_name": full_name,
        "created_at_dt": created_at_dt,
        "mobile_number": mobile_number,
        "updated_at_dt": updated_at_dt,
        "language_preference": language_preference,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    mobile_number: str = raw_data.mobile_number
    role: str = raw_data.role
    language_preference: str = raw_data.language_preference
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "full_name": full_name,
            "created_at_dt": created_at_dt,
            "mobile_number": mobile_number,
            "updated_at_dt": updated_at_dt,
            "language_preference": language_preference,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """9sxn4LrX_w2iWTKJUkpjpW_MOc_5SmtKivGD6oeYh9A="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res
