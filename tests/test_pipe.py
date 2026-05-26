from sling.pipe import pipe

def test_pipe():
    add1 = lambda x: x + 1
    mul2 = lambda x: x * 2

    p = pipe(add1, mul2)
    assert p(5) == 12 # (5+1)*2

def test_pipe_context():
    from sling.context import Context
    ctx = Context(method="GET", path="/", params={}, query={}, headers={}, body=None, env={})

    add_h = lambda c: c.with_header("X-App", "Sling")
    set_p = lambda c: c.with_path("/new")

    p = pipe(add_h, set_p)
    ctx2 = p(ctx)

    assert ctx2.headers == {"X-App": "Sling"}
    assert ctx2.path == "/new"
