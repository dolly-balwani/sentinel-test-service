import pytest

from src.auth import AuthService


@pytest.fixture
def auth_service():
    return AuthService()


def test_valid_authorization_header(auth_service):
    """should fix the original bug: a well‑formed header is parsed correctly"""
    token_type, token = auth_service.parse_auth_header("Bearer abc123")
    assert token_type == "Bearer"
    assert token == "abc123"


def test_missing_authorization_header(auth_service):
    """should handle error case Z: missing header raises a clear ValueError"""
    with pytest.raises(ValueError) as exc_info:
        auth_service.parse_auth_header(None)
    assert "missing" in str(exc_info.value).lower()


def test_malformed_authorization_header(auth_service):
    """should handle edge case X: malformed header (no space) raises ValueError"""
    with pytest.raises(ValueError) as exc_info:
        auth_service.parse_auth_header("BearerOnly")
    assert "invalid" in str(exc_info.value).lower()


def test_header_with_extra_parts(auth_service):
    """should not regress on Y: header with more than two parts still returns first two parts"""
    token_type, token = auth_service.parse_auth_header("Bearer abc123 extra")
    assert token_type == "Bearer"
    assert token == "abc123"
