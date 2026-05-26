from sling.context import Context

def test_context_immutable():
    ctx = Context(method="GET", path="/", params={}, query={}, headers={}, body=None, env={})
    ctx2 = ctx.with_header("X-Test", "Value")

    assert ctx.headers == {}
    assert ctx2.headers == {"X-Test": "Value"}
    assert ctx2.method == "GET"

def test_context_with_body():
    ctx = Context(method="POST", path="/", params={}, query={}, headers={}, body=None, env={})
    ctx2 = ctx.with_body({"a": 1})

    assert ctx.body is None
    assert ctx2.body == {"a": 1}
