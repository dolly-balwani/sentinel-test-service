import pytest

from src.auth import AuthService


@pytest.fixture
def auth_service():
    return AuthService()


def test_should_fix_the_original_bug(auth_service):
    """When the Authorization header is missing (None), the method should raise a ValueError
    instead of raising an AttributeError or crashing.
    """
    with pytest.raises(ValueError) as exc_info:
        auth_service.parse_auth_header(None)
    assert "Invalid Authorization header" in str(exc_info.value)


def test_should_handle_edge_case_x(auth_service):
    """When the header is malformed (no space separating type and token), a ValueError should be raised.
    """
    malformed_header = "BearerTokenWithoutSpace"
    with pytest.raises(ValueError) as exc_info:
        auth_service.parse_auth_header(malformed_header)
    assert "Invalid Authorization header" in str(exc_info.value)


def test_should_not_regress_on_y(auth_service):
    """A well‑formed header should be parsed correctly, returning the token type and token.
    This ensures the original functionality still works after the fix.
    """
    header = "Bearer abcdef12345"
    token_type, token = auth_service.parse_auth_header(header)
    assert token_type == "Bearer"
    assert token == "abcdef12345"


def test_should_handle_error_case_z(auth_service):
    """Headers that contain extra whitespace after the token type should still be parsed.
    The split is limited to one occurrence, so the token may contain spaces – this is acceptable.
    """
    header = "Bearer   token with spaces"
    token_type, token = auth_service.parse_auth_header(header)
    assert token_type == "Bearer"
    # token should retain the leading spaces after the first split
    assert token == "  token with spaces"
