"""给 uvicorn drumcan.app:app 留的入口，装配在 main.create_app。"""

from drumcan.main import app

__all__ = ["app"]
