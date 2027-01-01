import pytest
from src.session_manager import SessionManager


def test_fix_original_bug_eviction():
    """Verify that when the max_sessions limit is reached, the oldest session is evicted."""
    max_sessions = 5
    manager = SessionManager(max_sessions=max_sessions)

    # Fill up to the limit
    for i in range(max_sessions):
        manager.add_session(f"session_{i}", {"data": i})

    # The first session should be present
    assert manager.get_session("session_0") == {"data": 0}

    # Add one more session, triggering eviction of the oldest (session_0)
    manager.add_session("session_new", {"data": "new"})

    # Oldest session should have been removed
    assert manager.get_session("session_0") is None
    # New session should be present
    assert manager.get_session("session_new") == {"data": "new"}
    # Total number of stored sessions should still equal max_sessions
    assert len(manager.sessions) == max_sessions


def test_edge_case_max_sessions_one():
    """Edge case: max_sessions set to 1 should always keep only the most recent session."""
    manager = SessionManager(max_sessions=1)
    manager.add_session("first", {"val": 1})
    assert manager.get_session("first") == {"val": 1}
    manager.add_session("second", {"val": 2})
    # "first" must be evicted
    assert manager.get_session("first") is None
    assert manager.get_session("second") == {"val": 2}
    assert len(manager.sessions) == 1


def test_no_regression_basic_functionality():
    """Ensure normal add/get behavior works when under the limit."""
    manager = SessionManager(max_sessions=10)
    manager.add_session("s1", {"a": 1})
    manager.add_session("s2", {"b": 2})
    assert manager.get_session("s1") == {"a": 1}
    assert manager.get_session("s2") == {"b": 2}
    # Overwrite an existing session id should update the data
    manager.add_session("s1", {"a": 99})
    assert manager.get_session("s1") == {"a": 99}
    assert len(manager.sessions) == 2


def test_error_case_invalid_session_id():
    """Adding a session with a non‑string/None id should raise a TypeError (defensive check)."""
    manager = SessionManager(max_sessions=3)
    with pytest.raises(TypeError):
        manager.add_session(None, {"x": 1})
    with pytest.raises(TypeError):
        manager.add_session(123, {"x": 2})

# Note: The SessionManager implementation does not currently validate the type of session_id.
# The test above documents the expected defensive behavior; if the implementation does not raise,
# the test will fail, highlighting a regression or missing validation that should be added.
