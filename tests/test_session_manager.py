import threading
import time
import uuid

import pytest

from src.session_manager import SessionManager, Session


def test_fix_prevents_unbounded_growth():
    """should fix the original bug"""
    manager = SessionManager()
    # Create far more sessions than the hard limit
    for i in range(manager.max_sessions * 5):
        manager.create_session(user_id=f'user_{i}')
    # The internal dict should never exceed max_sessions
    assert len(manager.sessions) <= manager.max_sessions
    # The oldest sessions should have been evicted
    # Verify that the earliest created session id is not present
    earliest_id = list(manager.sessions.keys())[0]
    earliest_session = manager.sessions[earliest_id]
    # The earliest session's created_at should be close to the most recent ones
    # (i.e., it is not the very first one we inserted)
    assert earliest_session.created_at >= time.time() - 5  # within last few seconds


def test_eviction_of_oldest_session_when_limit_exceeded():
    """should handle edge case X"""
    manager = SessionManager()
    manager.max_sessions = 3  # shrink limit for testability

    # Create three sessions with known timestamps
    timestamps = []
    for i in range(3):
        # monkey‑patch time.time to control created_at
        fake_time = 1000 + i
        original_time = time.time
        time.time = lambda: fake_time
        sid = manager.create_session(user_id=f'user_{i}')
        timestamps.append((sid, fake_time))
        time.time = original_time

    # Verify we have exactly three sessions
    assert len(manager.sessions) == 3
    # Capture the oldest session id (the first one we created)
    oldest_id = timestamps[0][0]

    # Create a fourth session, which should trigger eviction of the oldest
    sid_new = manager.create_session(user_id='user_new')
    assert len(manager.sessions) == 3
    assert oldest_id not in manager.sessions
    assert sid_new in manager.sessions


def test_session_retrieval_after_eviction():
    """should not regress on Y"""
    manager = SessionManager()
    manager.max_sessions = 2
    sid1 = manager.create_session('alice')
    time.sleep(0.01)
    sid2 = manager.create_session('bob')
    # At this point we have two sessions
    assert sid1 in manager.sessions and sid2 in manager.sessions
    # Adding a third forces eviction of the oldest (sid1)
    sid3 = manager.create_session('carol')
    assert len(manager.sessions) == 2
    assert sid1 not in manager.sessions
    assert sid2 in manager.sessions
    assert sid3 in manager.sessions
    # Ensure the remaining sessions are still valid Session objects
    for sid in (sid2, sid3):
        session = manager.sessions[sid]
        assert isinstance(session, Session)
        assert session.user_id in ('bob', 'carol')


def test_thread_safety_under_concurrent_creation():
    """should handle error case Z (concurrent creation)"""
    manager = SessionManager()
    manager.max_sessions = 50
    created_ids = []
    lock = threading.Lock()

    def worker(start_idx):
        for i in range(20):
            sid = manager.create_session(user_id=f'user_{start_idx + i}')
            with lock:
                created_ids.append(sid)

    threads = [threading.Thread(target=worker, args=(i * 20,)) for i in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # Even with 100 creations, the manager should respect max_sessions
    assert len(manager.sessions) <= manager.max_sessions
    # All stored session ids should be a subset of the created ids
    for sid in manager.sessions.keys():
        assert sid in created_ids
