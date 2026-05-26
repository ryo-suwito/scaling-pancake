import httpx
from typing import Any, Dict, Optional

class HttpClient:
    def __init__(self):
        self.client = httpx.Client()

    def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        body: Any = None,
        timeout: int = 10
    ) -> httpx.Response:
        kwargs = {
            "method": method,
            "url": url,
            "headers": headers,
            "params": params,
            "timeout": timeout
        }

        if isinstance(body, dict):
            kwargs["json"] = body
        elif isinstance(body, (bytes, str)):
            kwargs["content"] = body

        return self.client.request(**kwargs)
