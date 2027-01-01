class SessionManager:
    def __init__(self, max_sessions: int = 1000):
        self.max_sessions = max_sessions
        self.sessions = {}
    
    def add_session(self, session_id, data):
        # Evict the oldest session if we have reached the maximum allowed sessions
        if len(self.sessions) >= self.max_sessions:
            oldest_key = next(iter(self.sessions))
            del self.sessions[oldest_key]
        self.sessions[session_id] = data
    
    def get_session(self, session_id):
        return self.sessions.get(session_id)