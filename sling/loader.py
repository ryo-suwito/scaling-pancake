import importlib.util
import sys
from pathlib import Path
from typing import Type
from .resource import Resource

def load_resource(file_path: Path) -> Type[Resource]:
    # Use a unique module name based on the path to avoid collisions
    module_name = f"sling.routes.{file_path.stem}_{hash(str(file_path)) % 1000000}"
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module at {file_path}")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)

    # We expect the file to export a class named 'Route'
    if hasattr(module, "Route"):
        return getattr(module, "Route")

    # Fallback: look for any subclass of Resource
    for attr_name in dir(module):
        attr = getattr(module, attr_name)
        if (
            isinstance(attr, type) and
            issubclass(attr, Resource) and
            attr is not Resource
        ):
            return attr

    raise AttributeError(f"No Route class or Resource subclass found in {file_path}")
