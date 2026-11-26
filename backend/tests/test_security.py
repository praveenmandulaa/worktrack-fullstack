
import pytest
import jwt

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


@pytest.mark.unit
def test_password_hashing():

    password = "TestPassword@123"

    hashed = hash_password(password)

    assert hashed != password
    assert isinstance(hashed, str)


@pytest.mark.unit
def test_correct_password():

    password = "TestPassword@123"

    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


@pytest.mark.unit
def test_incorrect_password():

    hashed = hash_password("TestPassword@123")

    assert verify_password("WrongPassword", hashed) is False


@pytest.mark.unit
def test_password_hash_salt():

    password = "TestPassword@123"

    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash


@pytest.mark.unit
def test_create_access_token():

    token = create_access_token(1)

    assert isinstance(token, str)
    assert len(token.split(".")) == 3


@pytest.mark.unit
def test_decode_access_token():

    token = create_access_token(10)

    payload = decode_access_token(token)

    assert payload["sub"] == "10"
    assert "iat" in payload
    assert "exp" in payload
    assert payload["exp"] > payload["iat"]


@pytest.mark.unit
def test_invalid_access_token():

    with pytest.raises(jwt.InvalidTokenError):

        decode_access_token("invalid-token")
