"""已登录请求共用的连接与录包员。"""

from __future__ import annotations

from fastapi import Header, HTTPException

from drumcan.auth import operator_from_token
from drumcan.db import connect


def open_operator(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="需要先登录")
    token = authorization.split(" ", 1)[1].strip()
    conn = connect()
    try:
        operator = operator_from_token(conn, token)
        if operator is None:
            raise HTTPException(status_code=401, detail="登录已失效")
        yield {"conn": conn, "operator": operator, "token": token}
    finally:
        conn.close()
