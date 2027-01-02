from datetime import datetime, timedelta, timezone

import jwt

from backend.utils.security import (
    hash_password,
    verify_password,
    generate_access_token,
    decode_access_token
)


def test_password_hashing():
    password = "StrongPass123"
    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)


def test_wrong_password_rejected():
    hashed = hash_password("StrongPass123")

    assert not verify_password("WrongPass123", hashed)


def test_valid_token_accepted(app):
    with app.app_context():
        token = generate_access_token(1)
        payload = decode_access_token(token)

        assert payload is not None
        assert payload["sub"] == "1"


def test_expired_token_rejected(app):
    with app.app_context():
        now = datetime.now(timezone.utc)

        token = jwt.encode(
            {
                "sub": "1",
                "iat": now - timedelta(seconds=120),
                "exp": now - timedelta(seconds=60)
            },
            app.config["JWT_SECRET_KEY"],
            algorithm=app.config["JWT_ALGORITHM"]
        )

        assert decode_access_token(token) is None


def test_invalid_token_rejected(app):
    with app.app_context():
        assert decode_access_token("invalid.token.value") is None


def test_token_lifetime_is_120_seconds(app):
    with app.app_context():
        token = generate_access_token(1)

        payload = jwt.decode(
            token,
            app.config["JWT_SECRET_KEY"],
            algorithms=[app.config["JWT_ALGORITHM"]],
            options={"verify_exp": False}
        )

        assert payload["exp"] - payload["iat"] == 120
