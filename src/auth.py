class AuthService:
    def parse_auth_header(self, auth_header: str) -> dict:
        # BUG: If auth_header is None or missing Bearer prefix, crashes with AttributeError or ValueError
        if not auth_header or " " not in auth_header:
            raise ValueError("Invalid Authorization header")
        token_type, token = auth_header.split(" ", 1)
        if token_type.lower() != "bearer":
            raise ValueError("Only Bearer tokens are supported")
        return {"token": token, "valid": True}
