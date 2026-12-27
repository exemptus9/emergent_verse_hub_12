"""Strict CORS origin parsing. Wildcards are never accepted with credentials."""
import os
from urllib.parse import urlsplit


def parse_cors_origins(environ=None):
    """Return normalized HTTP(S) origins from CORS_ORIGINS and FRONTEND_URL.

    CORS_ORIGINS is a comma-separated allowlist. FRONTEND_URL is also included
    for deployments that already configure the public frontend there. Invalid
    values and wildcard entries are ignored; an empty result fails closed.
    """
    env = os.environ if environ is None else environ
    candidates = (env.get("CORS_ORIGINS", "") or "").split(",")
    frontend_url = (env.get("FRONTEND_URL", "") or "").strip()
    if frontend_url:
        candidates.append(frontend_url)

    origins = set()
    for candidate in candidates:
        value = candidate.strip()
        if not value or value == "*":
            continue
        try:
            parsed = urlsplit(value)
            # Accessing .port validates malformed/out-of-range port values.
            _ = parsed.port
        except ValueError:
            continue
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            continue
        if parsed.username or parsed.password:
            continue
        host = parsed.hostname
        if ":" in host and not host.startswith("["):
            host = f"[{host}]"
        netloc = f"{host}:{parsed.port}" if parsed.port else host
        origins.add(f"{parsed.scheme}://{netloc}")

    return sorted(origins)
