from cors_config import parse_cors_origins


def test_explicit_origins_are_normalized_and_deduplicated():
    env = {
        "CORS_ORIGINS": " https://rhymemosaic.com/app,https://www.rhymemosaic.com/,https://rhymemosaic.com ",
        "FRONTEND_URL": "https://rhymemosaic.com",
    }
    assert parse_cors_origins(env) == [
        "https://rhymemosaic.com",
        "https://www.rhymemosaic.com",
    ]


def test_frontend_url_is_used_when_explicit_list_is_absent():
    assert parse_cors_origins({"FRONTEND_URL": "https://example.com/app"}) == [
        "https://example.com"
    ]


def test_wildcards_and_non_http_schemes_are_rejected():
    env = {
        "CORS_ORIGINS": "*,javascript://example.com,file:///tmp,https://safe.example",
    }
    assert parse_cors_origins(env) == ["https://safe.example"]


def test_empty_configuration_fails_closed():
    assert parse_cors_origins({}) == []


def test_malformed_ports_and_embedded_credentials_are_rejected():
    env = {
        "CORS_ORIGINS": "https://example.com:99999,https://user:pass@example.com",
    }
    assert parse_cors_origins(env) == []
