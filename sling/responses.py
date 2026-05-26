from typing import Any, Dict, Optional

class Response:
    def __init__(
        self,
        body: Any,
        status: int = 200,
        headers: Optional[Dict[str, str]] = None
    ):
        self.body = body
        self.status = status
        self.headers = headers or {}

class JSONResponse(Response):
    def __init__(
        self,
        body: Any,
        status: int = 200,
        headers: Optional[Dict[str, str]] = None
    ):
        if headers is None:
            headers = {}
        headers["Content-Type"] = "application/json"
        super().__init__(body, status, headers)

class TextResponse(Response):
    def __init__(
        self,
        body: str,
        status: int = 200,
        headers: Optional[Dict[str, str]] = None
    ):
        if headers is None:
            headers = {}
        headers["Content-Type"] = "text/plain"
        super().__init__(body, status, headers)
