from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import User
from schemas import UserCreate, UserResponse,UserLogin
from security import hash_password,verify_password,create_access_token
from security import get_current_user_id,get_current_user
from security import require_admin
router = APIRouter(prefix="/users", tags=["Users"])
@router.post("/", response_model=UserResponse,
             status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    new_user = User(
    name=user.name,
    email=user.email,
    hashed_password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@router.get("/", response_model=list[UserResponse])
def get_users(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
    ):
    return db.query(User).all()


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
    ):
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(403, "Access denied")

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(404, "User not found")

    return user

@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if not db_user or not db_user.hashed_password:
        raise HTTPException(401, "Invalid email or password")

    if not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(401, "Invalid email or password")

    access_token = create_access_token(
    {"sub": str(db_user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
    


@router.get("/me", response_model=UserResponse)
def get_me(user: User = Depends(get_current_user)):
    return user