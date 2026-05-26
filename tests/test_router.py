import pytest
from pathlib import Path
from sling.router import Router

def test_router_matching(tmp_path):
    routes_dir = tmp_path / "routes"
    routes_dir.mkdir()

    (routes_dir / "index.py").write_text("from sling import Resource\nclass Route(Resource): pass")
    (routes_dir / "users.py").write_text("from sling import Resource\nclass Route(Resource): pass")

    users_dir = routes_dir / "users"
    users_dir.mkdir()
    (users_dir / "[id].py").write_text("from sling import Resource\nclass Route(Resource): pass")

    router = Router(routes_dir)

    assert router.match("/") is not None
    assert router.match("/users") is not None

    match = router.match("/users/123")
    assert match is not None
    assert match[1] == {"id": "123"}

    assert router.match("/notfound") is None
