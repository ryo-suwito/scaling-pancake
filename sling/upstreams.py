import random
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Union

@dataclass
class Upstream:
    url: str
    timeout: int = 10
    headers: Optional[Dict[str, str]] = None

class UpstreamResolver:
    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def resolve(self, service: str, method: str) -> Upstream:
        if "services" not in self.config or service not in self.config["services"]:
            raise ValueError(f"Service '{service}' not found in upstream config")

        svc_cfg = self.config["services"][service]

        if method.upper() == "GET":
            reads = svc_cfg.get("read")
            if not reads:
                # Fallback to write if no read is defined
                url = svc_cfg.get("write")
            elif isinstance(reads, list):
                url = random.choice(reads)
            else:
                url = reads
        else:
            url = svc_cfg.get("write")

        if not url:
            raise ValueError(f"No URL found for service '{service}' and method '{method}'")

        return Upstream(
            url=url.rstrip("/"),
            timeout=svc_cfg.get("timeout", 10),
            headers=svc_cfg.get("headers", {})
        )
