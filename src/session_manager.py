import threading
import uuid
import time
from typing import Dict

# Assuming a simple Session dataclass exists elsewhere
from .session import Session

class SessionManager:
    def __init__(self):
        self.sessions = {}
        self.lock = threading.Lock()
        self.max_sessions = 10000  # safeguard against unbounded growth

    def create_session(self, user_id: str) -> str:
        session_id = str(uuid.uuid4())
        session = Session(user_id=user_id, created_at=time.time())
        # BUG: unbounded sessions dict, never cleaned up
        with self.lock:
            if len(self.sessions) >= self.max_sessions:
                # Remove the oldest session(s) to stay within limit
                oldest = sorted(self.sessions.items(), key=lambda item: item[1].created_at)[:len(self.sessions) - self.max_sessions + 1]
                for old_id, _ in oldest:
                    del self.sessions[old_id]
            self.sessions[session_id] = session
        return session_id

    def get_session(self, session_id: str) -> Session:
        return self.sessions.get(session_id)

    def invalidate_session(self, session_id: str) -> None:
        with self.lock:
            self.sessions.pop(session_id, None)
