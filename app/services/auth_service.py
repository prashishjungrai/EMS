"""Authentication service — handles login and token generation."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.jwt import create_access_token
from app.core.password import verify_password
from app.core.exceptions import UnauthorizedException
from app.repositories.user_repository import UserRepository
from app.schemas.auth_schema import LoginRequest, TokenResponse


class AuthService:
    """Handles authentication logic."""

    def __init__(self, db: AsyncSession):
        self.user_repo = UserRepository(db)

    async def login(self, login_data: LoginRequest) -> TokenResponse:
        """Authenticate user and return JWT token."""
        user = await self.user_repo.get_by_email(login_data.email)

        if not user:
            raise UnauthorizedException(detail="Invalid email or password")

        if not verify_password(login_data.password, user.password_hash):
            raise UnauthorizedException(detail="Invalid email or password")

        if not user.is_active:
            raise UnauthorizedException(detail="Your account has been deactivated")

        # Create JWT token
        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role,
        }
        access_token = create_access_token(token_data)

        return TokenResponse(
            access_token=access_token,
            user_id=user.id,
            role=user.role,
            email=user.email,
            department_ward_id=user.department_ward_id,
        )
