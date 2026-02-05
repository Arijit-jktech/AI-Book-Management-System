"""
Unit tests for security module.
"""

from datetime import timedelta
from jose import jwt
import pytest
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    decode_token,
    TokenData
)
from app.core.config import settings

def test_password_hashing():
    """Test password hashing and verification."""
    password = "SecretPassword123"
    hashed = get_password_hash(password)
    
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False

def test_verify_password_invalid_hash():
    """Test verification with invalid hash format."""
    assert verify_password("password", "not-a-hash") is False

def test_create_access_token():
    """Test JWT token creation."""
    token_data = TokenData(
        user_id=1,
        username="testuser",
        email="test@example.com",
        role="user"
    )
    
    token = create_access_token(token_data)
    assert isinstance(token, str)
    
    # Decode manually to check contents
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    assert payload["user_id"] == 1
    assert payload["username"] == "testuser"
    assert "exp" in payload

def test_create_access_token_custom_expiry():
    """Test JWT token with custom expiration."""
    token_data = TokenData(
        user_id=1,
        username="testuser",
        email="test@example.com",
        role="user"
    )
    expires = timedelta(minutes=10)
    token = create_access_token(token_data, expires_delta=expires)
    assert isinstance(token, str)

def test_decode_token_success():
    """Test successful token decoding."""
    token_data = TokenData(
        user_id=1,
        username="testuser",
        email="test@example.com",
        role="user"
    )
    token = create_access_token(token_data)
    
    decoded = decode_token(token)
    assert decoded is not None
    assert decoded.user_id == 1
    assert decoded.username == "testuser"
    assert decoded.email == "test@example.com"

def test_decode_token_invalid():
    """Test decoding invalid token."""
    assert decode_token("invalid-token") is None

def test_decode_token_expired():
    """Test decoding expired token."""
    token_data = TokenData(
        user_id=1,
        username="testuser",
        email="test@example.com",
        role="user"
    )
    # Create a token that expires in the past
    expires = timedelta(minutes=-10)
    token = create_access_token(token_data, expires_delta=expires)
    
    assert decode_token(token) is None

def test_decode_token_missing_fields():
    """Test decoding token with missing required fields."""
    to_encode = {"some": "data"}
    token = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    
    assert decode_token(token) is None
