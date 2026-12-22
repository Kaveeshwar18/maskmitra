"""Create an admin account: .venv/bin/python create_admin.py

This is the only way to get one. The website can only create normal accounts.
"""

import sys
from getpass import getpass

from pydantic import ValidationError

from app.api.auth import Credentials
from app.core.settings import load_env_file
from app.db.users import create_user


def main() -> None:
    load_env_file()
    email = input("Email: ")
    password = getpass("Password, at least 8 characters: ")
    if getpass("The same password again: ") != password:
        sys.exit("The two passwords are different. Nothing was saved.")
    try:
        account = Credentials(email=email, password=password)
    except ValidationError as error:
        # The full error text would show the password.
        sys.exit("\n".join(f"{problem['loc'][0]}: {problem['msg']}" for problem in error.errors()))
    if create_user(account.email, account.password, role="admin") is None:
        sys.exit("This email already has an account. Nothing was changed.")
    print("The admin account is ready.")


if __name__ == "__main__":
    main()
