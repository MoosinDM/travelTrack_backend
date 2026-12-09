from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
import bcrypt
from ..core.config import settings


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a hashed password"""
    # bcrypt has a 72-byte limit, truncate if necessary
    password_bytes = plain_password.encode('utf-8')
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
    return bcrypt.checkpw(password_bytes, hashed_password.encode('utf-8'))


def get_password_hash(password: str) -> str:
    """Hash a password"""
    # bcrypt has a 72-byte limit, truncate if necessary
    password_bytes = password.encode('utf-8')
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT refresh token"""
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """Decode and verify a JWT token"""
    try:
        print(f"[DEBUG] decode_token: Attempting to decode token")
        print(f"[DEBUG] decode_token: SECRET_KEY = {settings.SECRET_KEY[:20]}...")
        print(f"[DEBUG] decode_token: ALGORITHM = {settings.ALGORITHM}")
        print(f"[DEBUG] decode_token: Current UTC time = {datetime.now(timezone.utc)}")

        # First decode without verification to check expiration
        try:
            unverified_payload = jwt.decode(token, options={"verify_signature": False})
            exp = unverified_payload.get("exp")
            if exp:
                exp_datetime = datetime.fromtimestamp(exp, tz=timezone.utc)
                print(f"[DEBUG] decode_token: Token expiration time = {exp_datetime}")
                print(f"[DEBUG] decode_token: Time until expiration = {exp_datetime - datetime.now(timezone.utc)}")
        except Exception as e:
            print(f"[DEBUG] decode_token: Could not decode unverified payload - {str(e)}")

        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        print(f"[DEBUG] decode_token: Successfully decoded token")
        return payload
    except jwt.ExpiredSignatureError as e:
        print(f"[DEBUG] decode_token: Token has expired - {str(e)}")
        return None
    except JWTError as e:
        print(f"[DEBUG] decode_token: JWTError occurred - {str(e)}")
        return None
    except Exception as e:
        print(f"[DEBUG] decode_token: Unexpected error - {str(e)}")
        return None
