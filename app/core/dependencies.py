
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from sqlalchemy.orm import Session
from ..services.security import decode_token
from ..core.config import settings
from ..core.database import get_db
from ..models.user import User

security = HTTPBearer()


async def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Extract and validate the user ID from the JWT token.

    Args:
        credentials: HTTP Authorization credentials containing the JWT token

    Returns:
        str: The user ID extracted from the token's 'sub' claim

    Raises:
        HTTPException: If the token is invalid or doesn't contain a user ID
    """
    try:
        token = credentials.credentials
        print(f"[DEBUG] Attempting to decode token: {token[:50]}...")  # Log first 50 chars

        payload = decode_token(token)

        if payload is None:
            print(f"[DEBUG] Token decode returned None - likely invalid signature or expired")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials - token decode failed",
                headers={"WWW-Authenticate": "Bearer"},
            )

        print(f"[DEBUG] Token payload: {payload}")

        user_id: Optional[str] = payload.get("sub")
        if user_id is None:
            print(f"[DEBUG] Token payload missing 'sub' claim")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials - missing user ID",
                headers={"WWW-Authenticate": "Bearer"},
            )

        print(f"[DEBUG] Successfully extracted user_id: {user_id}")
        return user_id
    except HTTPException:
        raise
    except Exception as e:
        print(f"[DEBUG] Unexpected error in get_current_user_id: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> User:
    """
    Get the current authenticated user from the database.

    Args:
        user_id: The user ID extracted from the JWT token
        db: Database session

    Returns:
        User: The user object

    Raises:
        HTTPException: If the user is not found
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user
