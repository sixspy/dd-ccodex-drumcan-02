"""登录与当前录包员。"""

from __future__ import annotations

from fastapi import APIRouter, Header, HTTPException

from drumcan.auth import authenticate, create_session, drop_session, operator_from_token
from drumcan.db import connect
from drumcan.routers.schemas import LoginIn

router = APIRouter(prefix="/api/session", tags=["session"])


def _token_from(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="需要先登录")
    return authorization.split(" ", 1)[1].strip()


@router.post("/login")
def login(body: LoginIn):
    conn = connect()
    try:
        operator = authenticate(conn, body.username, body.password)
        if operator is None:
            raise HTTPException(status_code=401, detail="账号或口令不对")
        token = create_session(conn, operator["id"])
        return {
            "ok": True,
            "token": token,
            "username": operator["username"],
            "display_name": operator["display_name"],
        }
    finally:
        conn.close()


@router.post("/logout")
def logout(authorization: str | None = Header(default=None)):
    token = _token_from(authorization)
    conn = connect()
    try:
        drop_session(conn, token)
        return {"ok": True}
    finally:
        conn.close()


@router.get("/me")
def me(authorization: str | None = Header(default=None)):
    token = _token_from(authorization)
    conn = connect()
    try:
        operator = operator_from_token(conn, token)
        if operator is None:
            raise HTTPException(status_code=401, detail="登录已失效")
        return {"ok": True, "username": operator["username"], "display_name": operator["display_name"]}
    finally:
        conn.close()
