import uuid
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest, UserResponse
from app.seed.demo_data import DEMO_USER_EMAIL
from app.utils.exceptions import BadRequestError, NotFoundError


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = UserRepository(db)

    def register(self, request: RegisterRequest) -> AuthResponse:
        email = request.email.strip().lower()
        if self.repo.get_by_email(email) is not None:
            raise BadRequestError("Email is already registered.", code="EMAIL_EXISTS")

        user = User(
            full_name=request.full_name.strip(),
            email=email,
            password_hash=hash_password(request.password),
            is_demo=False,
        )
        self.repo.create(user)
        self.db.commit()
        return self._to_auth_response(user)

    def login(self, request: LoginRequest) -> AuthResponse:
        user = self.repo.get_by_email(request.email)
        if user is None or not verify_password(request.password, user.password_hash):
            raise BadRequestError("Invalid email or password.", code="INVALID_CREDENTIALS")
        return self._to_auth_response(user)

    def demo_login(self) -> AuthResponse:
        user = self.repo.get_by_email(DEMO_USER_EMAIL)
        if user is None:
            raise NotFoundError("Demo user is not initialized.")
        return self._to_auth_response(user)

    def get_user(self, user_id: uuid.UUID) -> UserResponse:
        user = self.repo.get_by_id(user_id)
        if user is None:
            raise NotFoundError("User account not found.")
        return UserResponse.model_validate(user)

    def _to_auth_response(self, user: User) -> AuthResponse:
        token = create_access_token(
            user_id=user.id,
            email=user.email,
            full_name=user.full_name,
            is_demo=user.is_demo,
        )
        return AuthResponse(
            access_token=token,
            token_type="Bearer",
            user=UserResponse.model_validate(user),
        )
