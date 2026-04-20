from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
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
    meta = store.create_session(title=body)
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


async def post_user(
    request: Request,
    db: Session,
    raw_data: schemas.PostUser,
):
    email: str = raw_data.email
    password: str = raw_data.password
    phone: str = raw_data.phone

    record_to_be_added = {"email": email, "phone": phone, "password": password}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    user_insert_a_records = new_users.to_dict()

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_insert_a_records": user_insert_a_records},
    }
    return res


async def get_user_id(request: Request, db: Session, id: Union[int, float]):

    u = aliased(models.Users)
    query = db.query(models.Users, u)

    query = query.join(u, and_(models.Users.id == id))

    get_a_rec = query.first()

    if get_a_rec:
        s1, s2 = get_a_rec
        get_a_rec = {
            "get_a_rec_1": s1.to_dict() if hasattr(s1, "to_dict") else vars(s1),
            "get_a_rec_2": s2.to_dict() if hasattr(s2, "to_dict") else vars(s2),
        }

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"get_a_records": get_a_rec},
    }
    return res


async def get_test(request: Request, db: Session):

    try:
        var1 = 1
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    var2: str = "shivam"

    var1 = "nckjdns"

    user_list = []  # Creating new list

    # Add element to the list 'user_list'
    user_list.insert(0, var2)

    length = len(user_list)

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"var1": var1, "var2": var2, "length": length, "userlist": user_list},
    }
    return res
