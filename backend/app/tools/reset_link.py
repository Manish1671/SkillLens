"""Print a password reset link, for sites that do not send email.

    python -m app.tools.reset_link student@example.com

Give it only to the person who owns the account.
"""

import sys

from app.core.database import SessionLocal
from app.repositories.user_repository import UserRepository
from app.services.email_service import reset_message


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    with SessionLocal() as session:
        user = UserRepository().find_by_email(session, sys.argv[1])
        if user is None:
            print("No account uses that email.")
            return 1
        print(reset_message(user).link)
        print("It works once, for one hour.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
