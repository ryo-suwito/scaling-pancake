from dataclasses import dataclass, replace
from typing import Any, Dict, Optional

@dataclass(frozen=True)
class Context:
    method: str
    path: str
    params: Dict[str, Any]
    query: Dict[str, Any]
    headers: Dict[str, str]
    body: Any
    env: Dict[str, Any]

    def with_header(self, key: str, value: str) -> "Context":
        headers = {**self.headers, key: value}
        return replace(self, headers=headers)

    def with_headers(self, headers: Dict[str, str]) -> "Context":
        new_headers = {**self.headers, **headers}
        return replace(self, headers=new_headers)

    def with_body(self, body: Any) -> "Context":
        return replace(self, body=body)

    def with_path(self, path: str) -> "Context":
        return replace(self, path=path)

    def with_params(self, params: Dict[str, Any]) -> "Context":
        return replace(self, params=params)
