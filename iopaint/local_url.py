"""Allow navigation only to this machine's own UI."""

from urllib.parse import urlparse

_LOOPBACK = {"127.0.0.1", "localhost", "::1"}


def is_loopback_url(url: str) -> bool:
    if not isinstance(url, str) or not url:
        return False
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower()
    return parsed.scheme in ("http", "https") and host in _LOOPBACK
