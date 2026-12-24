"""Accounts: register, log in, log out, and the check of who is sending a request."""

import os
from typing import Annotated, Any

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field, StringConstraints

from app.core.limits import RateLimit
from app.core.login import LOGIN_SECONDS, make_token, password_is_right, read_token
from app.core.settings import is_local
from app.db.demo import create_demo_user
from app.db.models import User
from app.db.users import create_user, find_user, get_user

COOKIE = "maskmitra_login"

address_limit = RateLimit(60, minutes=15)  # logins and new accounts from one network address
account_limit = RateLimit(10, minutes=15)  # password guesses for one account, from anywhere
user_limit = RateLimit(120)  # everything a logged-in user does

router = APIRouter(prefix="/api/auth")

Email = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        to_lower=True,
        max_length=254,
        pattern=r"^[A-Za-z0-9._%+'-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$",
    ),
]


class Credentials(BaseModel):
    """There is no field for the role, so nobody can register as an admin."""

    email: Email = Field(examples=["priya@example.com"])
    password: str = Field(min_length=8, max_length=128, repr=False, examples=["a-made-up-password"])


def current_user(token: Annotated[str | None, Cookie(alias=COOKIE)] = None) -> User:
    """Return the user this request belongs to, or refuse it."""
    user_id = read_token(token) if token else None
    if user_id:
        user_limit.check(user_id)
        # Asked every time, so a deleted account or a changed role counts at once.
        if user := get_user(user_id):
            return user
    raise HTTPException(401, "Please log in.")


CurrentUser = Annotated[User, Depends(current_user)]


def only_admins(user: CurrentUser) -> None:
    if user.role != "admin":
        raise HTTPException(403, "Only admins can open this.")


class Account(BaseModel):
    role: str


@router.get("/me")
def who_am_i(user: CurrentUser) -> Account:
    """Tells the page whether to show the dashboard button. The server still checks every time."""
    return Account(role=user.role)


@router.post("/register", status_code=204)
def register(credentials: Credentials, request: Request, response: Response) -> None:
    """Create an account with the role "user", and log in."""
    address_limit.check(_address(request))
    user_id = create_user(credentials.email, credentials.password)
    if user_id is None:
        raise HTTPException(409, "This email already has an account. Please log in.")
    response.set_cookie(value=make_token(user_id), max_age=LOGIN_SECONDS, **_cookie_rules())


@router.post("/login", status_code=204)
def login(credentials: Credentials, request: Request, response: Response) -> None:
    address_limit.check(_address(request))
    account_limit.check(credentials.email)
    user = find_user(credentials.email)
    if user is None or not password_is_right(credentials.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password.")
    response.set_cookie(value=make_token(user.id), max_age=LOGIN_SECONDS, **_cookie_rules())


@router.post("/demo", status_code=204)
def demo(request: Request, response: Response) -> None:
    """Open a new account with example chats, for visitors who only want to look around."""
    address_limit.check(_address(request))
    response.set_cookie(
        value=make_token(create_demo_user()), max_age=LOGIN_SECONDS, **_cookie_rules()
    )


@router.post("/logout", status_code=204)
def logout(response: Response) -> None:
    response.delete_cookie(**_cookie_rules())


def _cookie_rules() -> dict[str, Any]:
    return {
        "key": COOKIE,
        "httponly": True,  # scripts in the page cannot read it
        "samesite": "strict",  # other websites cannot make the browser send it
        "secure": not is_local(),  # sent over HTTPS only
    }


def _address(request: Request) -> str:
    """The visitor's network address.

    On a host, every request comes from the host's own proxy. CLIENT_ADDRESS_HEADER names the header
    in which the host writes the real address. It must be one that visitors cannot set themselves.
    """
    header = os.environ.get("CLIENT_ADDRESS_HEADER")
    if header and (address := request.headers.get(header)):
        return address
    return request.client.host if request.client else "unknown"
