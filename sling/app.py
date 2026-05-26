from typing import Any, Dict, Optional
from .router import Router
from .context import Context
from .responses import Response, JSONResponse
from .upstreams import UpstreamResolver
from .client import HttpClient

class SlingApp:
    def __init__(self, router: Router, upstream_resolver: UpstreamResolver, env: Optional[Dict[str, Any]] = None):
        self.router = router
        self.upstream_resolver = upstream_resolver
        self.env = env or {}
        self.env.update({
            "upstreams": self.upstream_resolver,
            "client": HttpClient()
        })

    def handle(self, ctx: Context) -> Any:
        match = self.router.match(ctx.path)
        if not match:
            return JSONResponse({"error": "Not Found"}, status=404)

        resource_class, params = match
        resource = resource_class()

        # Merge dynamic path params into context
        ctx = ctx.with_params(params)

        method_name = ctx.method.lower()
        handler = getattr(resource, method_name, None)

        if not handler:
            return JSONResponse({"error": "Method Not Allowed"}, status=405)

        # Before hooks
        for hook in getattr(resource, "before", []):
            ctx = hook(ctx)

        # Execution
        response = handler(ctx)

        # After hooks
        for hook in getattr(resource, "after", []):
            response = hook(response)

        return response
