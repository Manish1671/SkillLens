from datetime import UTC, datetime
from uuid import UUID

from app.core.auth_errors import (
    EmailAlreadyExistsError,
    InvalidCredentialsError,
    InvalidTokenError,
)
from app.core.exceptions import AppError
from app.core.security import (
    fingerprint,
    hash_password,
    normalize_email,
    read_token,
    verify_password,
)
from app.models.assessment import (
    EvidenceItem,
    Recommendation,
    SkillAssessmentSnapshot,
    SkillMastery,
)
from app.models.attempt import Attempt, AttemptEvent
from app.models.placement_action import PlacementAction
from app.models.readiness import LearnerTarget
from app.models.user import User
from app.models.workspace import LearnerProfile
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest
from app.seed.demo_script import DEMO_EMAIL
from app.services.email_service import RESET, UNSUBSCRIBE, VERIFY
from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session


class AuthService:
    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository

    def register(self, session: Session, payload: RegisterRequest) -> User:
        normalized_email = normalize_email(payload.email)
        if self._users.email_exists(session, normalized_email):
            raise EmailAlreadyExistsError()

        user = self._users.create(
            session,
            email=normalized_email,
            password_hash=hash_password(payload.password),
            display_name=payload.display_name,
        )
        session.commit()
        session.refresh(user)
        return user

    def authenticate(self, session: Session, payload: LoginRequest) -> User:
        user = self._users.find_by_email(session, payload.email)
        if user is None or not verify_password(payload.password, user.password_hash):
            raise InvalidCredentialsError()
        return user

    def get_user_by_id(self, session: Session, user_id: str | UUID) -> User | None:
        return self._users.find_by_id(session, user_id)

    def find_by_email(self, session: Session, email: str) -> User | None:
        return self._users.find_by_email(session, email)

    # Links from emails

    def _from_link(self, session: Session, token: str, purpose: str, secret) -> User:
        """`secret` reads the value a link was tied to. If it has changed, the link is used up."""
        dead = InvalidTokenError("This link has expired or was already used.", "invalid_link")
        dead.status_code = 400
        try:
            user_id, claims = read_token(token, purpose)
        except InvalidTokenError:
            raise dead from None
        user = self._users.find_by_id(session, user_id)
        if user is None or claims.get("fp") != fingerprint(secret(user)):
            raise dead
        return user

    def reset_password(self, session: Session, token: str, password: str) -> User:
        user = self._from_link(session, token, RESET, lambda row: row.password_hash)
        # Opening the link proves the address is theirs.
        user.email_verified_at = user.email_verified_at or datetime.now(UTC)
        self.set_password(session, user, password)
        return user

    def verify_email(self, session: Session, token: str) -> None:
        user = self._from_link(session, token, VERIFY, lambda row: row.email)
        if user.email_verified_at is None:
            user.email_verified_at = datetime.now(UTC)
            session.commit()

    def unsubscribe(self, session: Session, token: str) -> None:
        user = self._from_link(session, token, UNSUBSCRIBE, lambda row: row.email)
        session.execute(
            update(LearnerProfile)
            .where(LearnerProfile.user_id == user.id)
            .values(weekly_email=False, reminder_email=False)
        )
        session.commit()

    # Account changes

    def confirm(self, user: User, password: str) -> None:
        """Before anything that cannot be undone. The shared sample account stays as it is."""
        if user.email == DEMO_EMAIL:
            raise AppError(
                "The sample account is shared and cannot be changed.", "demo_account", 403
            )
        if not verify_password(password, user.password_hash):
            raise AppError("That password is not right.", "wrong_password", 400)

    def set_password(self, session: Session, user: User, password: str) -> None:
        user.password_hash = hash_password(password)
        # Every other device has to sign in again.
        user.token_version += 1
        session.commit()

    def delete_account(self, session: Session, user: User) -> None:
        """Everything the learner made goes with them. Order follows the foreign keys."""
        attempts = select(Attempt.id).where(Attempt.user_id == user.id)
        session.execute(delete(AttemptEvent).where(AttemptEvent.attempt_id.in_(attempts)))
        for model in (
            PlacementAction,
            Recommendation,
            SkillAssessmentSnapshot,
            EvidenceItem,
            SkillMastery,
            LearnerTarget,
            Attempt,
        ):
            session.execute(delete(model).where(model.user_id == user.id))
        # Everything else is removed by the database along with the user.
        session.execute(delete(User).where(User.id == user.id))
        session.commit()
