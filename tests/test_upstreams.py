import pytest
from sling.upstreams import UpstreamResolver

def test_upstream_resolver_get_random():
    config = {
        "services": {
            "test": {
                "read": ["http://r1", "http://r2"],
                "write": "http://w1"
            }
        }
    }
    resolver = UpstreamResolver(config)

    # Check multiple times to increase chance of seeing both
    urls = set()
    for _ in range(20):
        upstream = resolver.resolve("test", "GET")
        urls.add(upstream.url)

    assert "http://r1" in urls or "http://r2" in urls
    assert "http://w1" not in urls

def test_upstream_resolver_post_write():
    config = {
        "services": {
            "test": {
                "read": ["http://r1"],
                "write": "http://w1"
            }
        }
    }
    resolver = UpstreamResolver(config)

    upstream = resolver.resolve("test", "POST")
    assert upstream.url == "http://w1"
