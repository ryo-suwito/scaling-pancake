import json
from pathlib import Path
from sling import Router, UpstreamResolver, SlingApp, Context
from sling.adapters.terminal import TerminalAdapter

# Setup
app_dir = Path("sample_app")
router = Router(app_dir / "app" / "routes")

with open(app_dir / "configs" / "upstreams.json") as f:
    config = json.load(f)

resolver = UpstreamResolver(config)
app = SlingApp(router, resolver)
terminal = TerminalAdapter(app)

print("--- Testing GET / ---")
terminal.call("GET", "/")

print("\n--- Testing with custom route logic ---")
# Manually add a route for demonstration
routes_dir = app_dir / "app" / "routes"
with open(routes_dir / "echo.py", "w") as f:
    f.write("""from sling import Resource, JSONResponse

class Route(Resource):
    def post(self, ctx):
        return JSONResponse({
            "received": ctx.body,
            "path": ctx.path,
            "method": ctx.method
        })
""")

# Re-init router to pick up new file
router = Router(routes_dir)
app.router = router

terminal.call("POST", "/echo", body={"hello": "sling"})
