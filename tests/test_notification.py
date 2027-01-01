import pytest
from unittest.mock import Mock, patch

# Assuming the function to test is named `notify_partner` and lives in webhook.notification
from webhook.notification import notify_partner


def test_should_fix_the_original_bug_timeout_is_handled():
    """When the partner endpoint times out, the function should return None instead of raising."""
    with patch('webhook.notification.requests.post') as mock_post:
        # Configure the mock to raise a Timeout exception
        mock_post.side_effect = __import__('requests').exceptions.Timeout()
        result = notify_partner({"order_id": 123})
        assert result is None


def test_should_handle_edge_case_successful_response_returns_json():
    """When the partner responds successfully, the JSON payload is returned unchanged."""
    mock_response = Mock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {"status": "ok", "partner_id": 42}
    with patch('webhook.notification.requests.post', return_value=mock_response) as mock_post:
        payload = {"order_id": 456}
        result = notify_partner(payload)
        # Ensure the request was made with the correct arguments
        mock_post.assert_called_once_with(
            __import__('webhook.notification').PARTNER_URL,
            json=payload,
            timeout=5,
        )
        assert result == {"status": "ok", "partner_id": 42}


def test_should_not_regress_on_http_error_raises_exception():
    """If the partner returns an HTTP error, the original raise_for_status behaviour is preserved."""
    mock_response = Mock()
    # Simulate a 500 error
    http_error = __import__('requests').exceptions.HTTPError()
    mock_response.raise_for_status.side_effect = http_error
    with patch('webhook.notification.requests.post', return_value=mock_response):
        with pytest.raises(__import__('requests').exceptions.HTTPError):
            notify_partner({"order_id": 789})


def test_should_handle_error_case_other_exceptions_propagate():
    """Exceptions other than Timeout (e.g., ConnectionError) should not be swallowed."""
    with patch('webhook.notification.requests.post') as mock_post:
        mock_post.side_effect = __import__('requests').exceptions.ConnectionError()
        with pytest.raises(__import__('requests').exceptions.ConnectionError):
            notify_partner({"order_id": 101})
