import os
import sys
import json
import argparse
import shutil
from pathlib import Path

def new_project(name: str):
    root = Path(name)
    if root.exists():
        print(f"Directory {name} already exists.")
        return

    os.makedirs(root / "app" / "routes")
    os.makedirs(root / "app" / "services")
    os.makedirs(root / "configs")

    with open(root / "configs" / "upstreams.json", "w") as f:
        json.dump({
            "services": {
                "example": {
                    "read": ["https://httpbin.org/get"],
                    "write": "https://httpbin.org/post"
                }
            }
        }, f, indent=2)

    with open(root / "app" / "routes" / "index.py", "w") as f:
        f.write("""from sling import Resource

class Route(Resource):
    service = "example"

    def get(self, ctx):
        return self.relay(ctx)
""")

    with open(root / "sling.toml", "w") as f:
        f.write('[app]\nname = "{}"\nroutes = "app/routes"\nupstreams = "configs/upstreams.json"\n'.format(name))

    print(f"Created new Sling project: {name}")

def main():
    parser = argparse.ArgumentParser(prog="sling")
    subparsers = parser.add_subparsers(dest="command")

    new_parser = subparsers.add_parser("new")
    new_parser.add_argument("name")

    call_parser = subparsers.add_parser("call")
    call_parser.add_argument("method")
    call_parser.add_argument("path")
    call_parser.add_argument("--body", help="JSON body or path to JSON file")

    args = parser.parse_args()

    if args.command == "new":
        new_project(args.name)
    elif args.command == "call":
        config_path = Path("sling.toml")
        if not config_path.exists():
            print("Not in a Sling project (sling.toml not found)")
            return

        # Basic mock of app loading for CLI
        from sling import Router, UpstreamResolver, SlingApp
        from sling.adapters.terminal import TerminalAdapter

        # Simple parsing for this POC
        routes_dir = Path("app/routes")
        upstreams_path = Path("configs/upstreams.json")

        if not routes_dir.exists() or not upstreams_path.exists():
            print("Required directories 'app/routes' or 'configs/upstreams.json' missing")
            return

        router = Router(routes_dir)
        with open(upstreams_path) as f:
            config = json.load(f)

        resolver = UpstreamResolver(config)
        app = SlingApp(router, resolver)
        terminal = TerminalAdapter(app)

        body = args.body
        if body and body.startswith("{"):
            body = json.loads(body)
        elif body and Path(body).exists():
            with open(body) as f:
                body = json.load(f)

        terminal.call(args.method, args.path, body=body)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
