"""
DASHKA SIGN EASY - Authentication Endpoints
Handles user registration, login, OAuth, and token refresh
"""

from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr, Field

from app.config import settings

router = APIRouter()

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_PREFIX}/auth/login")


# ============ SCHEMAS ============

class UserCreate(BaseModel):
    """Schema for user registration."""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    full_name: str = Field(..., min_length=2, max_length=255)


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Schema for user response (public data)."""
    id: str
    email: EmailStr
    full_name: str
    avatar_url: str | None = None
    plan: str = "free"
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Schema for authentication token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenPayload(BaseModel):
    """Schema for JWT token payload."""
    sub: str  # user_id
    exp: datetime
    type: str  # "access" or "refresh"


class AuthResponse(BaseModel):
    """Schema for auth response with user and tokens."""
    user: UserResponse
    tokens: TokenResponse


# ============ HELPERS ============

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Generate password hash."""
    return pwd_context.hash(password)


def create_token(user_id: str, token_type: str = "access") -> str:
    """
    Create JWT token.
    
    Args:
        user_id: User's UUID
        token_type: "access" or "refresh"
    
    Returns:
        Encoded JWT token
    """
    if token_type == "access":
        expire_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    else:
        expire_delta = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    
    expire = datetime.now(timezone.utc) + expire_delta
    
    payload = {
        "sub": user_id,
        "exp": expire,
        "type": token_type,
        "iat": datetime.now(timezone.utc),
    }
    
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> TokenPayload:
    """
    Decode and validate JWT token.
    
    Args:
        token: JWT token string
    
    Returns:
        TokenPayload with user_id and expiration
    
    Raises:
        HTTPException: If token is invalid or expired
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        return TokenPayload(**payload)
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from e


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> dict:
    """
    Dependency to get current authenticated user.
    
    TODO: Replace with actual database lookup
    """
    payload = decode_token(token)
    
    if payload.type != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )
    
    # TODO: Fetch user from database
    # For now, return mock user
    return {
        "id": payload.sub,
        "email": "user@example.com",
        "full_name": "Test User",
        "plan": "free",
    }


# Type alias for dependency injection
CurrentUser = Annotated[dict, Depends(get_current_user)]


# ============ ENDPOINTS ============

@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """
    Register a new user.
    
    Creates a new user account and returns authentication tokens.
    """
    # TODO: Check if user already exists in database
    # TODO: Create user in database
    
    # Mock user creation
    import uuid
    user_id = str(uuid.uuid4())
    
    # Generate tokens
    access_token = create_token(user_id, "access")
    refresh_token = create_token(user_id, "refresh")
    
    return AuthResponse(
        user=UserResponse(
            id=user_id,
            email=user_data.email,
            full_name=user_data.full_name,
            created_at=datetime.now(timezone.utc),
        ),
        tokens=TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        ),
    )


@router.post("/login", response_model=AuthResponse)
async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    """
    Login with email and password.
    
    Returns authentication tokens on successful login.
    """
    # TODO: Fetch user from database
    # TODO: Verify password
    
    # Mock authentication
    import uuid
    user_id = str(uuid.uuid4())
    
    # For now, accept any credentials (REMOVE IN PRODUCTION)
    if not form_data.username or not form_data.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    # Generate tokens
    access_token = create_token(user_id, "access")
    refresh_token = create_token(user_id, "refresh")
    
    return AuthResponse(
        user=UserResponse(
            id=user_id,
            email=form_data.username,
            full_name="Test User",
            created_at=datetime.now(timezone.utc),
        ),
        tokens=TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        ),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(refresh_token: str):
    """
    Refresh access token using refresh token.
    """
    payload = decode_token(refresh_token)
    
    if payload.type != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )
    
    # Generate new access token
    access_token = create_token(payload.sub, "access")
    new_refresh_token = create_token(payload.sub, "refresh")
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: CurrentUser):
    """
    Get current authenticated user's profile.
    """
    return UserResponse(
        id=current_user["id"],
        email=current_user["email"],
        full_name=current_user["full_name"],
        plan=current_user.get("plan", "free"),
        created_at=datetime.now(timezone.utc),  # TODO: Get from DB
    )


@router.post("/logout")
async def logout(current_user: CurrentUser):
    """
    Logout current user.
    
    TODO: Implement token blacklisting with Redis
    """
    return {"message": "Successfully logged out"}
