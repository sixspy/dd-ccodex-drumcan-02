"""鼓罐录包服务。单进程托管接口和页面。"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from drumcan.config import PORT, frontend_dir
from drumcan.db import connect, init_db
from drumcan.routers import feed_rt, load_rt, logbook_rt, registry_rt, scrap_rt, session_rt
from drumcan.services.seed_svc import seed_if_empty


def create_app() -> FastAPI:
    init_db()
    conn = connect()
    try:
        seed_if_empty(conn)
    finally:
        conn.close()
    app = FastAPI(title="鼓罐录包", version="1.0.0")
    app.include_router(session_rt.router)
    app.include_router(registry_rt.router)
    app.include_router(feed_rt.router)
    app.include_router(logbook_rt.router)
    app.include_router(scrap_rt.router)
    app.include_router(load_rt.router)

    @app.exception_handler(HTTPException)
    def _http(_request, exc: HTTPException):
        message = exc.detail if isinstance(exc.detail, str) else "请求被拒绝"
        return JSONResponse({"ok": False, "message": message}, status_code=exc.status_code)

    @app.get("/api/health")
    def health():
        return {"ok": True, "service": "drumcan", "port": PORT}

    front = frontend_dir()
    assets = front / "assets"
    if assets.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets)), name="assets")

    index = front / "index.html"

    @app.get("/")
    def home():
        if not index.is_file():
            return JSONResponse({"ok": False, "message": "页面尚未放好"}, status_code=500)
        return FileResponse(str(index))

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=PORT)
