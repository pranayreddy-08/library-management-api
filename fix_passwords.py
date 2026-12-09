from database import SessionLocal
from models import User
from security import hash_password
import secrets

with SessionLocal() as db:
    users = db.query(User).filter(
        User.hashed_password.is_(None)
    ).all()

    for user in users:
        user.hashed_password = hash_password(secrets.token_urlsafe(32))

    db.commit()

    print("Passwords updated successfully!")