from typing import Any, Optional
from .context import Context

class Resource:
    service: Optional[str] = None
    before: list = []
    after: list = []

    def relay(self, ctx: Context) -> Any:
        service = self.service or ctx.env.get("default_service")
        if not service:
            raise ValueError("No service defined for relay")

        upstream = ctx.env["upstreams"].resolve(service, ctx.method)
        client = ctx.env["client"]

        headers = {
            **(upstream.headers or {}),
            **ctx.headers
        }

        return client.request(
            method=ctx.method,
            url=f"{upstream.url}{ctx.path}",
            headers=headers,
            params=ctx.query,
            body=ctx.body,
            timeout=upstream.timeout
        )

    def call(self, ctx: Context, service: str, path: Optional[str] = None, method: Optional[str] = None, body: Any = None) -> Any:
        upstream = ctx.env["upstreams"].resolve(service, method or ctx.method)
        client = ctx.env["client"]

        headers = {
            **(upstream.headers or {}),
            **ctx.headers
        }

        return client.request(
            method=method or ctx.method,
            url=f"{upstream.url}{path or ctx.path}",
            headers=headers,
            params=ctx.query,
            body=body if body is not None else ctx.body,
            timeout=upstream.timeout
        )
