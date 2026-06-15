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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrMTM2NjAwNDRAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiZjNlMDE3MThlYmJlNDFlMDk4ZTU5OGM2ZGIzYjU4MDMiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiS2h1c2hpIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgyMTExNjc4LCAiZXhwaXJ5X3RpbWUiOiAxNzgyMTExNjc4fdbFzAFQwDwrBR2JWqolk8cdAQMcCXVxZt-sg10qIIGiSHml68t9O2pfe-cOf2etpnqjNcWiFo9KxqR2u1golwc",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_f8b6fafd4850416da3626a17b0fa92fc",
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

    secret_key = """pKma-5Jt8cg4d_vowg_VRdk_5tzmC7VaUn-UDg09_No="""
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


async def get_outfit_items(
    request: Request,
    db: Session,
):

    query = db.query(models.OutfitItems)

    outfit_items_all = query.all()
    outfit_items_all = (
        [new_data.to_dict() for new_data in outfit_items_all]
        if outfit_items_all
        else outfit_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outfit_items_all": outfit_items_all},
    }
    return res


async def get_outfit_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OutfitItems)
    query = query.filter(and_(models.OutfitItems.id == id))

    outfit_items_one = query.first()

    outfit_items_one = (
        (
            outfit_items_one.to_dict()
            if hasattr(outfit_items_one, "to_dict")
            else vars(outfit_items_one)
        )
        if outfit_items_one
        else outfit_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outfit_items_one": outfit_items_one},
    }
    return res


async def post_outfit_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostOutfitItems,
):
    outfit_id: Union[int, float] = raw_data.outfit_id
    wardrobe_item_id: Union[int, float] = raw_data.wardrobe_item_id

    record_to_be_added = {"outfit_id": outfit_id, "wardrobe_item_id": wardrobe_item_id}
    new_outfit_items = models.OutfitItems(**record_to_be_added)
    db.add(new_outfit_items)
    db.commit()
    db.refresh(new_outfit_items)
    outfit_items_inserted_record = new_outfit_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outfit_items_inserted_record": outfit_items_inserted_record},
    }
    return res


async def put_outfit_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOutfitItemsId,
):
    id: str = raw_data.id
    outfit_id: Union[int, float] = raw_data.outfit_id
    wardrobe_item_id: Union[int, float] = raw_data.wardrobe_item_id

    query = db.query(models.OutfitItems)
    query = query.filter(and_(models.OutfitItems.id == id))
    outfit_items_edited_record = query.first()

    if outfit_items_edited_record:
        for key, value in {
            "id": id,
            "outfit_id": outfit_id,
            "wardrobe_item_id": wardrobe_item_id,
        }.items():
            setattr(outfit_items_edited_record, key, value)

        db.commit()

        db.refresh(outfit_items_edited_record)

        outfit_items_edited_record = (
            outfit_items_edited_record.to_dict()
            if hasattr(outfit_items_edited_record, "to_dict")
            else vars(outfit_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outfit_items_edited_record": outfit_items_edited_record},
    }
    return res


async def get_daily_outfit_suggestions(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyOutfitSuggestions)

    daily_outfit_suggestions_all = query.all()
    daily_outfit_suggestions_all = (
        [new_data.to_dict() for new_data in daily_outfit_suggestions_all]
        if daily_outfit_suggestions_all
        else daily_outfit_suggestions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_outfit_suggestions_all": daily_outfit_suggestions_all},
    }
    return res


async def delete_outfit_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OutfitItems)
    query = query.filter(and_(models.OutfitItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        outfit_items_deleted = record_to_delete.to_dict()
    else:
        outfit_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outfit_items_deleted": outfit_items_deleted},
    }
    return res


async def post_trips(
    request: Request,
    db: Session,
    raw_data: schemas.PostTrips,
):
    user_id: Union[int, float] = raw_data.user_id
    destination: str = raw_data.destination
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    activities: str = raw_data.activities
    day_outfit_plan: str = raw_data.day_outfit_plan
    is_packed: Union[int, float] = raw_data.is_packed
    weather_forecast: str = raw_data.weather_forecast
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "end_date": end_date,
        "is_packed": is_packed,
        "activities": activities,
        "start_date": start_date,
        "destination": destination,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "day_outfit_plan": day_outfit_plan,
        "weather_forecast": weather_forecast,
    }
    new_trips = models.Trips(**record_to_be_added)
    db.add(new_trips)
    db.commit()
    db.refresh(new_trips)
    trips_inserted_record = new_trips.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_inserted_record": trips_inserted_record},
    }
    return res


async def get_daily_outfit_suggestions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyOutfitSuggestions)
    query = query.filter(and_(models.DailyOutfitSuggestions.id == id))

    daily_outfit_suggestions_one = query.first()

    daily_outfit_suggestions_one = (
        (
            daily_outfit_suggestions_one.to_dict()
            if hasattr(daily_outfit_suggestions_one, "to_dict")
            else vars(daily_outfit_suggestions_one)
        )
        if daily_outfit_suggestions_one
        else daily_outfit_suggestions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_outfit_suggestions_one": daily_outfit_suggestions_one},
    }
    return res


async def post_daily_outfit_suggestions(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyOutfitSuggestions,
):
    user_id: Union[int, float] = raw_data.user_id
    outfit_id: Union[int, float] = raw_data.outfit_id
    suggestion_date: str = convert_to_datetime(raw_data.suggestion_date)
    weather_snapshot: str = raw_data.weather_snapshot
    calendar_event_context: str = raw_data.calendar_event_context
    was_accepted: Union[int, float] = raw_data.was_accepted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "outfit_id": outfit_id,
        "was_accepted": was_accepted,
        "created_at_dt": created_at_dt,
        "suggestion_date": suggestion_date,
        "weather_snapshot": weather_snapshot,
        "calendar_event_context": calendar_event_context,
    }
    new_daily_outfit_suggestions = models.DailyOutfitSuggestions(**record_to_be_added)
    db.add(new_daily_outfit_suggestions)
    db.commit()
    db.refresh(new_daily_outfit_suggestions)
    daily_outfit_suggestions_inserted_record = new_daily_outfit_suggestions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "daily_outfit_suggestions_inserted_record": daily_outfit_suggestions_inserted_record
        },
    }
    return res


async def get_trips(
    request: Request,
    db: Session,
):

    query = db.query(models.Trips)

    trips_all = query.all()
    trips_all = (
        [new_data.to_dict() for new_data in trips_all] if trips_all else trips_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_all": trips_all},
    }
    return res


async def put_daily_outfit_suggestions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyOutfitSuggestionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    outfit_id: Union[int, float] = raw_data.outfit_id
    suggestion_date: str = convert_to_datetime(raw_data.suggestion_date)
    weather_snapshot: str = raw_data.weather_snapshot
    calendar_event_context: str = raw_data.calendar_event_context
    was_accepted: Union[int, float] = raw_data.was_accepted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DailyOutfitSuggestions)
    query = query.filter(and_(models.DailyOutfitSuggestions.id == id))
    daily_outfit_suggestions_edited_record = query.first()

    if daily_outfit_suggestions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "outfit_id": outfit_id,
            "was_accepted": was_accepted,
            "created_at_dt": created_at_dt,
            "suggestion_date": suggestion_date,
            "weather_snapshot": weather_snapshot,
            "calendar_event_context": calendar_event_context,
        }.items():
            setattr(daily_outfit_suggestions_edited_record, key, value)

        db.commit()

        db.refresh(daily_outfit_suggestions_edited_record)

        daily_outfit_suggestions_edited_record = (
            daily_outfit_suggestions_edited_record.to_dict()
            if hasattr(daily_outfit_suggestions_edited_record, "to_dict")
            else vars(daily_outfit_suggestions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "daily_outfit_suggestions_edited_record": daily_outfit_suggestions_edited_record
        },
    }
    return res


async def get_trips_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Trips)
    query = query.filter(and_(models.Trips.id == id))

    trips_one = query.first()

    trips_one = (
        (trips_one.to_dict() if hasattr(trips_one, "to_dict") else vars(trips_one))
        if trips_one
        else trips_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_one": trips_one},
    }
    return res


async def delete_daily_outfit_suggestions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyOutfitSuggestions)
    query = query.filter(and_(models.DailyOutfitSuggestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_outfit_suggestions_deleted = record_to_delete.to_dict()
    else:
        daily_outfit_suggestions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_outfit_suggestions_deleted": daily_outfit_suggestions_deleted},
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

    secret_key = """pKma-5Jt8cg4d_vowg_VRdk_5tzmC7VaUn-UDg09_No="""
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


async def put_trips_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTripsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    destination: str = raw_data.destination
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    activities: str = raw_data.activities
    day_outfit_plan: str = raw_data.day_outfit_plan
    is_packed: Union[int, float] = raw_data.is_packed
    weather_forecast: str = raw_data.weather_forecast
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Trips)
    query = query.filter(and_(models.Trips.id == id))
    trips_edited_record = query.first()

    if trips_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "end_date": end_date,
            "is_packed": is_packed,
            "activities": activities,
            "start_date": start_date,
            "destination": destination,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "day_outfit_plan": day_outfit_plan,
            "weather_forecast": weather_forecast,
        }.items():
            setattr(trips_edited_record, key, value)

        db.commit()

        db.refresh(trips_edited_record)

        trips_edited_record = (
            trips_edited_record.to_dict()
            if hasattr(trips_edited_record, "to_dict")
            else vars(trips_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_edited_record": trips_edited_record},
    }
    return res


async def delete_trips_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Trips)
    query = query.filter(and_(models.Trips.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        trips_deleted = record_to_delete.to_dict()
    else:
        trips_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_deleted": trips_deleted},
    }
    return res


async def get_shopping_guard_checks(
    request: Request,
    db: Session,
):

    query = db.query(models.ShoppingGuardChecks)

    shopping_guard_checks_all = query.all()
    shopping_guard_checks_all = (
        [new_data.to_dict() for new_data in shopping_guard_checks_all]
        if shopping_guard_checks_all
        else shopping_guard_checks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shopping_guard_checks_all": shopping_guard_checks_all},
    }
    return res


async def get_wardrobe_items(
    request: Request,
    db: Session,
):

    query = db.query(models.WardrobeItems)

    wardrobe_items_all = query.all()
    wardrobe_items_all = (
        [new_data.to_dict() for new_data in wardrobe_items_all]
        if wardrobe_items_all
        else wardrobe_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wardrobe_items_all": wardrobe_items_all},
    }
    return res


async def get_wardrobe_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WardrobeItems)
    query = query.filter(and_(models.WardrobeItems.id == id))

    wardrobe_items_one = query.first()

    wardrobe_items_one = (
        (
            wardrobe_items_one.to_dict()
            if hasattr(wardrobe_items_one, "to_dict")
            else vars(wardrobe_items_one)
        )
        if wardrobe_items_one
        else wardrobe_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wardrobe_items_one": wardrobe_items_one},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_trip_packed_items(
    request: Request,
    db: Session,
):

    query = db.query(models.TripPackedItems)

    trip_packed_items_all = query.all()
    trip_packed_items_all = (
        [new_data.to_dict() for new_data in trip_packed_items_all]
        if trip_packed_items_all
        else trip_packed_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_packed_items_all": trip_packed_items_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def get_trip_packed_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TripPackedItems)
    query = query.filter(and_(models.TripPackedItems.id == id))

    trip_packed_items_one = query.first()

    trip_packed_items_one = (
        (
            trip_packed_items_one.to_dict()
            if hasattr(trip_packed_items_one, "to_dict")
            else vars(trip_packed_items_one)
        )
        if trip_packed_items_one
        else trip_packed_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_packed_items_one": trip_packed_items_one},
    }
    return res


async def post_trip_packed_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostTripPackedItems,
):
    trip_id: Union[int, float] = raw_data.trip_id
    wardrobe_item_id: Union[int, float] = raw_data.wardrobe_item_id
    is_checked: Union[int, float] = raw_data.is_checked

    record_to_be_added = {
        "trip_id": trip_id,
        "is_checked": is_checked,
        "wardrobe_item_id": wardrobe_item_id,
    }
    new_trip_packed_items = models.TripPackedItems(**record_to_be_added)
    db.add(new_trip_packed_items)
    db.commit()
    db.refresh(new_trip_packed_items)
    trip_packed_items_inserted_record = new_trip_packed_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "trip_packed_items_inserted_record": trip_packed_items_inserted_record
        },
    }
    return res


async def post_wardrobe_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostWardrobeItems,
):
    user_id: Union[int, float] = raw_data.user_id
    photo_url: str = raw_data.photo_url
    item_name: str = raw_data.item_name
    category: str = raw_data.category
    color_tags: str = raw_data.color_tags
    pattern: str = raw_data.pattern
    occasion_tags: str = raw_data.occasion_tags
    season_tags: str = raw_data.season_tags
    brand: str = raw_data.brand
    purchase_price: float = raw_data.purchase_price
    times_worn: Union[int, float] = raw_data.times_worn
    last_worn_date: str = convert_to_datetime(raw_data.last_worn_date)
    is_active: Union[int, float] = raw_data.is_active
    ai_generated_tags: str = raw_data.ai_generated_tags
    care_instructions: str = raw_data.care_instructions
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "brand": brand,
        "pattern": pattern,
        "user_id": user_id,
        "category": category,
        "is_active": is_active,
        "item_name": item_name,
        "photo_url": photo_url,
        "color_tags": color_tags,
        "times_worn": times_worn,
        "season_tags": season_tags,
        "created_at_dt": created_at_dt,
        "occasion_tags": occasion_tags,
        "updated_at_dt": updated_at_dt,
        "last_worn_date": last_worn_date,
        "purchase_price": purchase_price,
        "ai_generated_tags": ai_generated_tags,
        "care_instructions": care_instructions,
    }
    new_wardrobe_items = models.WardrobeItems(**record_to_be_added)
    db.add(new_wardrobe_items)
    db.commit()
    db.refresh(new_wardrobe_items)
    wardrobe_items_inserted_record = new_wardrobe_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wardrobe_items_inserted_record": wardrobe_items_inserted_record},
    }
    return res


async def put_wardrobe_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWardrobeItemsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    photo_url: str = raw_data.photo_url
    item_name: str = raw_data.item_name
    category: str = raw_data.category
    color_tags: str = raw_data.color_tags
    pattern: str = raw_data.pattern
    occasion_tags: str = raw_data.occasion_tags
    season_tags: str = raw_data.season_tags
    brand: str = raw_data.brand
    purchase_price: float = raw_data.purchase_price
    times_worn: Union[int, float] = raw_data.times_worn
    last_worn_date: str = convert_to_datetime(raw_data.last_worn_date)
    is_active: Union[int, float] = raw_data.is_active
    ai_generated_tags: str = raw_data.ai_generated_tags
    care_instructions: str = raw_data.care_instructions
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.WardrobeItems)
    query = query.filter(and_(models.WardrobeItems.id == id))
    wardrobe_items_edited_record = query.first()

    if wardrobe_items_edited_record:
        for key, value in {
            "id": id,
            "brand": brand,
            "pattern": pattern,
            "user_id": user_id,
            "category": category,
            "is_active": is_active,
            "item_name": item_name,
            "photo_url": photo_url,
            "color_tags": color_tags,
            "times_worn": times_worn,
            "season_tags": season_tags,
            "created_at_dt": created_at_dt,
            "occasion_tags": occasion_tags,
            "updated_at_dt": updated_at_dt,
            "last_worn_date": last_worn_date,
            "purchase_price": purchase_price,
            "ai_generated_tags": ai_generated_tags,
            "care_instructions": care_instructions,
        }.items():
            setattr(wardrobe_items_edited_record, key, value)

        db.commit()

        db.refresh(wardrobe_items_edited_record)

        wardrobe_items_edited_record = (
            wardrobe_items_edited_record.to_dict()
            if hasattr(wardrobe_items_edited_record, "to_dict")
            else vars(wardrobe_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wardrobe_items_edited_record": wardrobe_items_edited_record},
    }
    return res


async def delete_wardrobe_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WardrobeItems)
    query = query.filter(and_(models.WardrobeItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wardrobe_items_deleted = record_to_delete.to_dict()
    else:
        wardrobe_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wardrobe_items_deleted": wardrobe_items_deleted},
    }
    return res


async def get_shopping_guard_checks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShoppingGuardChecks)
    query = query.filter(and_(models.ShoppingGuardChecks.id == id))

    shopping_guard_checks_one = query.first()

    shopping_guard_checks_one = (
        (
            shopping_guard_checks_one.to_dict()
            if hasattr(shopping_guard_checks_one, "to_dict")
            else vars(shopping_guard_checks_one)
        )
        if shopping_guard_checks_one
        else shopping_guard_checks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shopping_guard_checks_one": shopping_guard_checks_one},
    }
    return res


async def post_shopping_guard_checks(
    request: Request,
    db: Session,
    raw_data: schemas.PostShoppingGuardChecks,
):
    user_id: Union[int, float] = raw_data.user_id
    scanned_item_photo_url: str = raw_data.scanned_item_photo_url
    scanned_item_description: str = raw_data.scanned_item_description
    similar_item_ids: str = raw_data.similar_item_ids
    similarity_score: float = raw_data.similarity_score
    decision: str = raw_data.decision
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "decision": decision,
        "created_at_dt": created_at_dt,
        "similar_item_ids": similar_item_ids,
        "similarity_score": similarity_score,
        "scanned_item_photo_url": scanned_item_photo_url,
        "scanned_item_description": scanned_item_description,
    }
    new_shopping_guard_checks = models.ShoppingGuardChecks(**record_to_be_added)
    db.add(new_shopping_guard_checks)
    db.commit()
    db.refresh(new_shopping_guard_checks)
    shopping_guard_checks_inserted_record = new_shopping_guard_checks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "shopping_guard_checks_inserted_record": shopping_guard_checks_inserted_record
        },
    }
    return res


async def put_shopping_guard_checks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShoppingGuardChecksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    scanned_item_photo_url: str = raw_data.scanned_item_photo_url
    scanned_item_description: str = raw_data.scanned_item_description
    similar_item_ids: str = raw_data.similar_item_ids
    similarity_score: float = raw_data.similarity_score
    decision: str = raw_data.decision
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ShoppingGuardChecks)
    query = query.filter(and_(models.ShoppingGuardChecks.id == id))
    shopping_guard_checks_edited_record = query.first()

    if shopping_guard_checks_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "decision": decision,
            "created_at_dt": created_at_dt,
            "similar_item_ids": similar_item_ids,
            "similarity_score": similarity_score,
            "scanned_item_photo_url": scanned_item_photo_url,
            "scanned_item_description": scanned_item_description,
        }.items():
            setattr(shopping_guard_checks_edited_record, key, value)

        db.commit()

        db.refresh(shopping_guard_checks_edited_record)

        shopping_guard_checks_edited_record = (
            shopping_guard_checks_edited_record.to_dict()
            if hasattr(shopping_guard_checks_edited_record, "to_dict")
            else vars(shopping_guard_checks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "shopping_guard_checks_edited_record": shopping_guard_checks_edited_record
        },
    }
    return res


async def delete_shopping_guard_checks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShoppingGuardChecks)
    query = query.filter(and_(models.ShoppingGuardChecks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shopping_guard_checks_deleted = record_to_delete.to_dict()
    else:
        shopping_guard_checks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shopping_guard_checks_deleted": shopping_guard_checks_deleted},
    }
    return res


async def get_calendar_events(
    request: Request,
    db: Session,
):

    query = db.query(models.CalendarEvents)

    calendar_events_all = query.all()
    calendar_events_all = (
        [new_data.to_dict() for new_data in calendar_events_all]
        if calendar_events_all
        else calendar_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"calendar_events_all": calendar_events_all},
    }
    return res


async def put_trip_packed_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTripPackedItemsId,
):
    id: str = raw_data.id
    trip_id: Union[int, float] = raw_data.trip_id
    wardrobe_item_id: Union[int, float] = raw_data.wardrobe_item_id
    is_checked: Union[int, float] = raw_data.is_checked

    query = db.query(models.TripPackedItems)
    query = query.filter(and_(models.TripPackedItems.id == id))
    trip_packed_items_edited_record = query.first()

    if trip_packed_items_edited_record:
        for key, value in {
            "id": id,
            "trip_id": trip_id,
            "is_checked": is_checked,
            "wardrobe_item_id": wardrobe_item_id,
        }.items():
            setattr(trip_packed_items_edited_record, key, value)

        db.commit()

        db.refresh(trip_packed_items_edited_record)

        trip_packed_items_edited_record = (
            trip_packed_items_edited_record.to_dict()
            if hasattr(trip_packed_items_edited_record, "to_dict")
            else vars(trip_packed_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_packed_items_edited_record": trip_packed_items_edited_record},
    }
    return res


async def delete_trip_packed_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TripPackedItems)
    query = query.filter(and_(models.TripPackedItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        trip_packed_items_deleted = record_to_delete.to_dict()
    else:
        trip_packed_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_packed_items_deleted": trip_packed_items_deleted},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    height_cm: Union[int, float] = raw_data.height_cm
    body_type: str = raw_data.body_type
    location_city: str = raw_data.location_city
    style_preferences: str = raw_data.style_preferences
    subscription_tier: str = raw_data.subscription_tier
    avatar_image_url: str = raw_data.avatar_image_url
    front_photo_url: str = raw_data.front_photo_url
    side_photo_url: str = raw_data.side_photo_url
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "body_type": body_type,
        "height_cm": height_cm,
        "display_name": display_name,
        "location_city": location_city,
        "updated_at_dt": updated_at_dt,
        "side_photo_url": side_photo_url,
        "front_photo_url": front_photo_url,
        "avatar_image_url": avatar_image_url,
        "style_preferences": style_preferences,
        "subscription_tier": subscription_tier,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def get_calendar_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CalendarEvents)
    query = query.filter(and_(models.CalendarEvents.id == id))

    calendar_events_one = query.first()

    calendar_events_one = (
        (
            calendar_events_one.to_dict()
            if hasattr(calendar_events_one, "to_dict")
            else vars(calendar_events_one)
        )
        if calendar_events_one
        else calendar_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"calendar_events_one": calendar_events_one},
    }
    return res


async def post_calendar_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostCalendarEvents,
):
    user_id: Union[int, float] = raw_data.user_id
    event_title: str = raw_data.event_title
    event_date: str = convert_to_datetime(raw_data.event_date)
    event_time: str = convert_to_datetime(raw_data.event_time)
    occasion_type: str = raw_data.occasion_type
    dress_code: str = raw_data.dress_code
    linked_outfit_id: Union[int, float] = raw_data.linked_outfit_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "dress_code": dress_code,
        "event_date": event_date,
        "event_time": event_time,
        "event_title": event_title,
        "created_at_dt": created_at_dt,
        "occasion_type": occasion_type,
        "updated_at_dt": updated_at_dt,
        "linked_outfit_id": linked_outfit_id,
    }
    new_calendar_events = models.CalendarEvents(**record_to_be_added)
    db.add(new_calendar_events)
    db.commit()
    db.refresh(new_calendar_events)
    calendar_events_inserted_record = new_calendar_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"calendar_events_inserted_record": calendar_events_inserted_record},
    }
    return res


async def get_style_insights(
    request: Request,
    db: Session,
):

    query = db.query(models.StyleInsights)

    style_insights_all = query.all()
    style_insights_all = (
        [new_data.to_dict() for new_data in style_insights_all]
        if style_insights_all
        else style_insights_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"style_insights_all": style_insights_all},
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


async def put_calendar_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCalendarEventsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    event_title: str = raw_data.event_title
    event_date: str = convert_to_datetime(raw_data.event_date)
    event_time: str = convert_to_datetime(raw_data.event_time)
    occasion_type: str = raw_data.occasion_type
    dress_code: str = raw_data.dress_code
    linked_outfit_id: Union[int, float] = raw_data.linked_outfit_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CalendarEvents)
    query = query.filter(and_(models.CalendarEvents.id == id))
    calendar_events_edited_record = query.first()

    if calendar_events_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "dress_code": dress_code,
            "event_date": event_date,
            "event_time": event_time,
            "event_title": event_title,
            "created_at_dt": created_at_dt,
            "occasion_type": occasion_type,
            "updated_at_dt": updated_at_dt,
            "linked_outfit_id": linked_outfit_id,
        }.items():
            setattr(calendar_events_edited_record, key, value)

        db.commit()

        db.refresh(calendar_events_edited_record)

        calendar_events_edited_record = (
            calendar_events_edited_record.to_dict()
            if hasattr(calendar_events_edited_record, "to_dict")
            else vars(calendar_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"calendar_events_edited_record": calendar_events_edited_record},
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


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    height_cm: Union[int, float] = raw_data.height_cm
    body_type: str = raw_data.body_type
    location_city: str = raw_data.location_city
    style_preferences: str = raw_data.style_preferences
    subscription_tier: str = raw_data.subscription_tier
    avatar_image_url: str = raw_data.avatar_image_url
    front_photo_url: str = raw_data.front_photo_url
    side_photo_url: str = raw_data.side_photo_url
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "body_type": body_type,
            "height_cm": height_cm,
            "display_name": display_name,
            "location_city": location_city,
            "updated_at_dt": updated_at_dt,
            "side_photo_url": side_photo_url,
            "front_photo_url": front_photo_url,
            "avatar_image_url": avatar_image_url,
            "style_preferences": style_preferences,
            "subscription_tier": subscription_tier,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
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


async def get_style_insights_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StyleInsights)
    query = query.filter(and_(models.StyleInsights.id == id))

    style_insights_one = query.first()

    style_insights_one = (
        (
            style_insights_one.to_dict()
            if hasattr(style_insights_one, "to_dict")
            else vars(style_insights_one)
        )
        if style_insights_one
        else style_insights_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"style_insights_one": style_insights_one},
    }
    return res


async def get_outfits(
    request: Request,
    db: Session,
):

    query = db.query(models.Outfits)

    outfits_all = query.all()
    outfits_all = (
        [new_data.to_dict() for new_data in outfits_all] if outfits_all else outfits_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outfits_all": outfits_all},
    }
    return res


async def post_style_insights(
    request: Request,
    db: Session,
    raw_data: schemas.PostStyleInsights,
):
    user_id: Union[int, float] = raw_data.user_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    total_items: Union[int, float] = raw_data.total_items
    active_items_count: Union[int, float] = raw_data.active_items_count
    utilization_rate: float = raw_data.utilization_rate
    most_worn_item_id: Union[int, float] = raw_data.most_worn_item_id
    least_worn_item_id: Union[int, float] = raw_data.least_worn_item_id
    total_wardrobe_value: float = raw_data.total_wardrobe_value
    insights_json: str = raw_data.insights_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "total_items": total_items,
        "created_at_dt": created_at_dt,
        "insights_json": insights_json,
        "snapshot_date": snapshot_date,
        "utilization_rate": utilization_rate,
        "most_worn_item_id": most_worn_item_id,
        "active_items_count": active_items_count,
        "least_worn_item_id": least_worn_item_id,
        "total_wardrobe_value": total_wardrobe_value,
    }
    new_style_insights = models.StyleInsights(**record_to_be_added)
    db.add(new_style_insights)
    db.commit()
    db.refresh(new_style_insights)
    style_insights_inserted_record = new_style_insights.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"style_insights_inserted_record": style_insights_inserted_record},
    }
    return res


async def get_outfits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Outfits)
    query = query.filter(and_(models.Outfits.id == id))

    outfits_one = query.first()

    outfits_one = (
        (
            outfits_one.to_dict()
            if hasattr(outfits_one, "to_dict")
            else vars(outfits_one)
        )
        if outfits_one
        else outfits_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outfits_one": outfits_one},
    }
    return res


async def put_style_insights_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStyleInsightsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    total_items: Union[int, float] = raw_data.total_items
    active_items_count: Union[int, float] = raw_data.active_items_count
    utilization_rate: float = raw_data.utilization_rate
    most_worn_item_id: Union[int, float] = raw_data.most_worn_item_id
    least_worn_item_id: Union[int, float] = raw_data.least_worn_item_id
    total_wardrobe_value: float = raw_data.total_wardrobe_value
    insights_json: str = raw_data.insights_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StyleInsights)
    query = query.filter(and_(models.StyleInsights.id == id))
    style_insights_edited_record = query.first()

    if style_insights_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "total_items": total_items,
            "created_at_dt": created_at_dt,
            "insights_json": insights_json,
            "snapshot_date": snapshot_date,
            "utilization_rate": utilization_rate,
            "most_worn_item_id": most_worn_item_id,
            "active_items_count": active_items_count,
            "least_worn_item_id": least_worn_item_id,
            "total_wardrobe_value": total_wardrobe_value,
        }.items():
            setattr(style_insights_edited_record, key, value)

        db.commit()

        db.refresh(style_insights_edited_record)

        style_insights_edited_record = (
            style_insights_edited_record.to_dict()
            if hasattr(style_insights_edited_record, "to_dict")
            else vars(style_insights_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"style_insights_edited_record": style_insights_edited_record},
    }
    return res


async def delete_calendar_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CalendarEvents)
    query = query.filter(and_(models.CalendarEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        calendar_events_deleted = record_to_delete.to_dict()
    else:
        calendar_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"calendar_events_deleted": calendar_events_deleted},
    }
    return res


async def post_outfits(
    request: Request,
    db: Session,
    raw_data: schemas.PostOutfits,
):
    user_id: Union[int, float] = raw_data.user_id
    occasion_label: str = raw_data.occasion_label
    weather_context: str = raw_data.weather_context
    worn_date: str = convert_to_datetime(raw_data.worn_date)
    is_favorite: Union[int, float] = raw_data.is_favorite
    source: str = raw_data.source
    avatar_preview_url: str = raw_data.avatar_preview_url
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "notes": notes,
        "source": source,
        "user_id": user_id,
        "worn_date": worn_date,
        "is_favorite": is_favorite,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "occasion_label": occasion_label,
        "weather_context": weather_context,
        "avatar_preview_url": avatar_preview_url,
    }
    new_outfits = models.Outfits(**record_to_be_added)
    db.add(new_outfits)
    db.commit()
    db.refresh(new_outfits)
    outfits_inserted_record = new_outfits.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outfits_inserted_record": outfits_inserted_record},
    }
    return res


async def put_outfits_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOutfitsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    occasion_label: str = raw_data.occasion_label
    weather_context: str = raw_data.weather_context
    worn_date: str = convert_to_datetime(raw_data.worn_date)
    is_favorite: Union[int, float] = raw_data.is_favorite
    source: str = raw_data.source
    avatar_preview_url: str = raw_data.avatar_preview_url
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Outfits)
    query = query.filter(and_(models.Outfits.id == id))
    outfits_edited_record = query.first()

    if outfits_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "source": source,
            "user_id": user_id,
            "worn_date": worn_date,
            "is_favorite": is_favorite,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "occasion_label": occasion_label,
            "weather_context": weather_context,
            "avatar_preview_url": avatar_preview_url,
        }.items():
            setattr(outfits_edited_record, key, value)

        db.commit()

        db.refresh(outfits_edited_record)

        outfits_edited_record = (
            outfits_edited_record.to_dict()
            if hasattr(outfits_edited_record, "to_dict")
            else vars(outfits_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outfits_edited_record": outfits_edited_record},
    }
    return res


async def delete_outfits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Outfits)
    query = query.filter(and_(models.Outfits.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        outfits_deleted = record_to_delete.to_dict()
    else:
        outfits_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outfits_deleted": outfits_deleted},
    }
    return res


async def delete_style_insights_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StyleInsights)
    query = query.filter(and_(models.StyleInsights.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        style_insights_deleted = record_to_delete.to_dict()
    else:
        style_insights_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"style_insights_deleted": style_insights_deleted},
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
            """pKma-5Jt8cg4d_vowg_VRdk_5tzmC7VaUn-UDg09_No=""",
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
