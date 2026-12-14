from src.services.auth import hash_password, verify_password, create_access_token, decode_access_token

def test_password_hash_and_verify():
    hashed = hash_password("correct horse")
    assert verify_password("correct horse", hashed)
    assert not verify_password("wrong", hashed)

def test_token_round_trip():
    token = create_access_token("advisor", "Advisor", secret="test-secret")
    payload = decode_access_token(token, secret="test-secret")
    assert payload["sub"] == "advisor"
    assert payload["role"] == "Advisor"
