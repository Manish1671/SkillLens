import logging
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Cookie, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.core.auth_errors import (
    AuthenticationError,
    InvalidCredentialsError,
    InvalidTokenError,
)
from app.core.config import settings
from app.core.database import get_db
from app.core.deps import CurrentUser, user_for_token
from app.core.exceptions import AppError
from app.core.rate_limit import login_limiter, mail_limiter
from app.core.security import (
    TOKEN_TYPE_REFRESH,
    create_access_token,
    create_refresh_token,
    normalize_email,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    AuthMessageResponse,
    AuthOptionsResponse,
    ChangePasswordRequest,
    DeleteAccountRequest,
    EmailRequest,
    LoginRequest,
    PublicUserResponse,
    RegisterRequest,
    ResetPasswordRequest,
    TokenRequest,
)
from app.schemas.mappers import to_public_user
from app.services.auth_service import AuthService
from app.services.email_service import reset_message, send_email, verify_message

router = APIRouter(prefix="/auth", tags=["auth"])

logger = logging.getLogger(__name__)

auth_service = AuthService(UserRepository())


def _set_auth_cookies(response: Response, user: User) -> None:
    access_token = create_access_token(user.id, user.token_version)
    refresh_token = create_refresh_token(user.id, user.token_version)
    response.set_cookie(
        key=settings.access_cookie_name,
        value=access_token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=settings.access_token_expire_minutes * 60,
        path=settings.cookie_path,
    )
    response.set_cookie(
        key=settings.refresh_cookie_name,
        value=refresh_token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60,
        path=settings.cookie_path,
    )


def _clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(
        key=settings.access_cookie_name,
        path=settings.cookie_path,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
    )
    response.delete_cookie(
        key=settings.refresh_cookie_name,
        path=settings.cookie_path,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
    )


def _client(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
    return forwarded or (request.client.host if request.client else "unknown")


def _limit_mail(*keys: str) -> None:
    for key in keys:
        mail_limiter.check(key)
        mail_limiter.record_failure(key)


@router.get("/options", response_model=AuthOptionsResponse)
def options() -> AuthOptionsResponse:
    return AuthOptionsResponse(email=settings.email_enabled, ai=bool(settings.anthropic_api_key))


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=PublicUserResponse)
def register(
    payload: RegisterRequest,
    tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
) -> PublicUserResponse:
    user = auth_service.register(db, payload)
    if settings.email_enabled:
        tasks.add_task(send_email, verify_message(user))
    return to_public_user(user)


@router.post("/login", response_model=PublicUserResponse)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
) -> PublicUserResponse:
    limit_key = f"{normalize_email(payload.email)}|{_client(request)}"
    login_limiter.check(limit_key)
    try:
        user = auth_service.authenticate(db, payload)
    except InvalidCredentialsError:
        login_limiter.record_failure(limit_key)
        logger.info("authentication_failed")
        raise
    login_limiter.reset(limit_key)
    _set_auth_cookies(response, user)
    return to_public_user(user)


@router.post("/logout", response_model=AuthMessageResponse)
def logout(response: Response) -> AuthMessageResponse:
    _clear_auth_cookies(response)
    return AuthMessageResponse(message="Logged out")


@router.post("/refresh", response_model=AuthMessageResponse)
def refresh(
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    refresh_token: Annotated[str | None, Cookie(alias=settings.refresh_cookie_name)] = None,
) -> AuthMessageResponse:
    if not refresh_token:
        raise AuthenticationError(detail="Refresh token missing", code="unauthorized")

    try:
        user = user_for_token(db, refresh_token, TOKEN_TYPE_REFRESH)
    except InvalidTokenError:
        raise AuthenticationError(
            detail="Invalid or expired refresh token",
            code="invalid_token",
        ) from None

    if user is None:
        raise AuthenticationError(detail="User not found", code="unauthorized")

    # Rotate refresh token on each refresh.
    _set_auth_cookies(response, user)
    return AuthMessageResponse(message="Token refreshed")


@router.get("/me", response_model=PublicUserResponse)
def me(current_user: CurrentUser) -> PublicUserResponse:
    return to_public_user(current_user)


@router.post("/forgot", response_model=AuthMessageResponse)
def forgot_password(
    payload: EmailRequest,
    request: Request,
    tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
) -> AuthMessageResponse:
    """The reply is the same whether or not the account exists."""
    if not settings.email_enabled:
        raise AppError("This site cannot send email yet.", "email_disabled", 503)
    _limit_mail(f"mail|{normalize_email(payload.email)}", f"ip|{_client(request)}")
    user = auth_service.find_by_email(db, payload.email)
    if user is not None:
        tasks.add_task(send_email, reset_message(user))
    return AuthMessageResponse(message="If that email has an account, a link is on its way.")


@router.post("/reset", response_model=PublicUserResponse)
def reset_password(
    payload: ResetPasswordRequest,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
) -> PublicUserResponse:
    user = auth_service.reset_password(db, payload.token, payload.password)
    _set_auth_cookies(response, user)
    return to_public_user(user)


@router.post("/verify", response_model=AuthMessageResponse)
def verify_email(
    payload: TokenRequest, db: Annotated[Session, Depends(get_db)]
) -> AuthMessageResponse:
    auth_service.verify_email(db, payload.token)
    return AuthMessageResponse(message="Email confirmed")


@router.post("/verify/resend", response_model=AuthMessageResponse)
def resend_verification(user: CurrentUser, tasks: BackgroundTasks) -> AuthMessageResponse:
    if not settings.email_enabled:
        raise AppError("This site cannot send email yet.", "email_disabled", 503)
    if user.email_verified_at is None:
        _limit_mail(f"mail|{user.email}")
        tasks.add_task(send_email, verify_message(user))
    return AuthMessageResponse(message="Email sent")


@router.post("/unsubscribe", response_model=AuthMessageResponse)
def unsubscribe(
    payload: TokenRequest, db: Annotated[Session, Depends(get_db)]
) -> AuthMessageResponse:
    auth_service.unsubscribe(db, payload.token)
    return AuthMessageResponse(message="Unsubscribed")


@router.put("/password", response_model=AuthMessageResponse)
def change_password(
    payload: ChangePasswordRequest,
    user: CurrentUser,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
) -> AuthMessageResponse:
    _confirm_password(user, payload.current_password)
    auth_service.set_password(db, user, payload.password)
    _set_auth_cookies(response, user)
    return AuthMessageResponse(message="Password changed")


@router.post("/delete-account", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(
    payload: DeleteAccountRequest,
    user: CurrentUser,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    _confirm_password(user, payload.password)
    auth_service.delete_account(db, user)
    _clear_auth_cookies(response)


def _confirm_password(user: User, password: str) -> None:
    key = f"confirm|{user.id}"
    login_limiter.check(key)
    try:
        auth_service.confirm(user, password)
    except AppError:
        login_limiter.record_failure(key)
        raise
    login_limiter.reset(key)
