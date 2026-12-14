import base64, hashlib, hmac, json, secrets, time
from src.config import APP_SECRET, TOKEN_TTL_SECONDS

ROLES = {"Administrator", "Advisor"}

def hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return base64.b64encode(salt + digest).decode("ascii")

def verify_password(password, stored_hash):
    try:
        raw = base64.b64decode(stored_hash.encode("ascii"))
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), raw[:16], 200_000)
        return hmac.compare_digest(actual, raw[16:])
    except (ValueError, TypeError):
        return False

def _b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

def create_access_token(username, role, secret=APP_SECRET):
    payload = {"sub": username, "role": role, "exp": int(time.time()) + TOKEN_TTL_SECONDS}
    encoded = _b64(json.dumps(payload, separators=(",", ":")).encode())
    signature = _b64(hmac.new(secret.encode(), encoded.encode(), hashlib.sha256).digest())
    return encoded + "." + signature

def decode_access_token(token, secret=APP_SECRET):
    try:
        encoded, signature = token.split(".", 1)
        expected = _b64(hmac.new(secret.encode(), encoded.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(signature, expected):
            raise ValueError("Bad signature")
        padded = encoded + "=" * (-len(encoded) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded.encode()))
        if payload.get("exp", 0) < int(time.time()) or payload.get("role") not in ROLES:
            raise ValueError("Expired or invalid token")
        return payload
    except Exception as exc:
        raise ValueError("Invalid or expired access token") from exc
