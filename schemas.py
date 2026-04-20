from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Users(BaseModel):
    email: str
    password: str
    phone: Optional[str]=None
    created_at: Optional[datetime.time]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    phone: Optional[str]=None
    created_at: Optional[datetime.time]=None
    class Config:
        from_attributes = True




class PostUser(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserIdQueryParams(BaseModel):
    """Query parameter validation for get_user_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
