import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Type
from .resource import Resource
from .loader import load_resource

class Router:
    def __init__(self, routes_dir: Path):
        self.routes_dir = routes_dir
        self.routes: List[Tuple[re.Pattern, Type[Resource]]] = []
        self._scan_routes()

    def _scan_routes(self):
        files = sorted(self.routes_dir.glob("**/*.py"))

        route_entries = []
        for file in files:
            if file.name.startswith("__"):
                continue

            relative_path = file.relative_to(self.routes_dir)
            route_path = "/" + str(relative_path.with_suffix("")).replace("\\", "/")

            # Handle index files
            is_index = False
            if route_path.endswith("/index"):
                route_path = route_path[:-6]
                if not route_path:
                    route_path = "/"
                is_index = True

            # Count dynamic segments for sorting
            dynamic_count = len(re.findall(r'\[[^\]]+\]', route_path))

            # Replace [id] with named regex group (?P<id>[^/]+)
            pattern_str = re.sub(r'\[([^\]]+)\]', r'(?P<\1>[^/]+)', route_path)

            # Exact match from start to end
            pattern = re.compile(f"^{pattern_str}$")

            try:
                resource_class = load_resource(file)
                # Store (dynamic_count, depth, original_path, pattern, resource_class)
                # Lower dynamic_count first (static first)
                # Then longer path (more specific)
                route_entries.append((dynamic_count, -len(route_path.split("/")), route_path, pattern, resource_class))
            except Exception as e:
                print(f"Error loading route {file}: {e}")

        # Sort so that static routes (dynamic_count=0) come before dynamic ones
        route_entries.sort()
        self.routes = [(e[3], e[4]) for e in route_entries]

    def match(self, path: str) -> Optional[Tuple[Type[Resource], Dict[str, str]]]:
        for pattern, resource_class in self.routes:
            match = pattern.match(path)
            if match:
                return resource_class, match.groupdict()
        return None
