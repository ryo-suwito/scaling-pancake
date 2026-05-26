import json
import asyncio
from typing import Any, Dict
from ..app import SlingApp
from ..context import Context
from ..responses import Response

class ASGIExtractor:
    def __init__(self, scope, receive):
        self.scope = scope
        self.receive = receive

    async def get_body(self):
        body = b""
        while True:
            message = await self.receive()
            if message["type"] == "http.request":
                body += message.get("body", b"")
                if not message.get("more_body", False):
                    break
        return body

    def get_query_params(self):
        query_string = self.scope.get("query_string", b"").decode()
        if not query_string:
            return {}
        return {k: v for k, v in [pair.split("=") for pair in query_string.split("&")]}

    def get_headers(self):
        return {k.decode(): v.decode() for k, v in self.scope.get("headers", [])}

class ASGIAdapter:
    def __init__(self, app: SlingApp):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return

        extractor = ASGIExtractor(scope, receive)

        method = scope["method"]
        path = scope["path"]
        query = extractor.get_query_params()
        headers = extractor.get_headers()
        raw_body = await extractor.get_body()

        body = None
        if raw_body:
            try:
                body = json.loads(raw_body)
            except:
                body = raw_body

        ctx = Context(
            method=method,
            path=path,
            params={},
            query=query,
            headers=headers,
            body=body,
            env=self.app.env
        )

        response = self.app.handle(ctx)

        # Standardize response
        status = 200
        headers = []
        body_content = b""

        if isinstance(response, Response):
            status = response.status
            headers = [(k.encode(), v.encode()) for k, v in response.headers.items()]
            if isinstance(response.body, (dict, list)):
                body_content = json.dumps(response.body).encode()
            elif isinstance(response.body, str):
                body_content = response.body.encode()
            elif isinstance(response.body, bytes):
                body_content = response.body
        elif hasattr(response, "status_code"): # httpx.Response
            status = response.status_code
            headers = [(k.encode(), v.encode()) for k, v in response.headers.items()]
            body_content = response.content
        elif isinstance(response, (dict, list)):
            status = 200
            headers = [(b"content-type", b"application/json")]
            body_content = json.dumps(response).encode()
        else:
            status = 200
            body_content = str(response).encode()

        await send({
            "type": "http.response.start",
            "status": status,
            "headers": headers
        })
        await send({
            "type": "http.response.body",
            "body": body_content
        })
