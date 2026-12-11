"""Pydantic request/response models for the API.

Field names are the JSON field names the generated client and its tests use, so
name each field for what it holds. One shared model describes every error body.
"""

from pydantic import BaseModel


class ErrorOut(BaseModel):
    """The body of every error response, whatever the endpoint."""

    error: str
    message: str


class SignupRequest(BaseModel):
    """Body of POST /auth/signup."""

    email: str
    password: str


class SignupResponse(BaseModel):
    """Body returned by POST /auth/signup: the created account and a live session."""

    user_id: str
    email: str
    session_token: str


class LoginRequest(BaseModel):
    """Body of POST /auth/login."""

    email: str
    password: str


class LoginResponse(BaseModel):
    """Body returned by POST /auth/login: an opaque session token for the signed-in person."""

    user_id: str
    email: str
    session_token: str


class LogoutResponse(BaseModel):
    """Body returned by POST /auth/logout: confirms the session has been ended."""

    status: str
