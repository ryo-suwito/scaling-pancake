import json
from ..app import SlingApp
from ..context import Context

class TerminalAdapter:
    def __init__(self, app: SlingApp):
        self.app = app

    def call(self, method: str, path: str, query: dict = None, headers: dict = None, body: any = None):
        ctx = Context(
            method=method.upper(),
            path=path,
            params={},
            query=query or {},
            headers=headers or {},
            body=body,
            env=self.app.env
        )

        response = self.app.handle(ctx)

        # Simple print for CLI
        if hasattr(response, "body"):
            print(f"Status: {response.status}")
            print(f"Body: {response.body}")
        elif hasattr(response, "status_code"): # httpx.Response
            print(f"Status: {response.status_code}")
            try:
                print(f"Body: {response.json()}")
            except:
                print(f"Body: {response.text}")
        else:
            print(f"Response: {response}")

        return response
