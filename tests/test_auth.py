from core.auth import AuthManager


def test_hash_and_verify_password():
    hashed = AuthManager.hash_password("S3cur3P@ss!")
    assert hashed != "S3cur3P@ss!"
    assert hashed.startswith("$2b$")
    assert AuthManager.verify_password("S3cur3P@ss!", hashed) is True
    assert AuthManager.verify_password("wrong-password", hashed) is False


def test_verify_password_handles_invalid_hash_gracefully():
    assert AuthManager.verify_password("anything", "not-a-valid-bcrypt-hash") is False
    assert AuthManager.verify_password("anything", "") is False
