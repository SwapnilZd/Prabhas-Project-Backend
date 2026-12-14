
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import User
from app.schemas import (
    UserRegister,
    UserLogin,
    UserUpdate,
    UserResponse,
    TokenResponse
)
from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)


router = APIRouter()


# 1. USER REGISTRATION
@router.post("/register", response_model=UserResponse, status_code=201)
def register_user(data: UserRegister, db: Session = Depends(get_db)):

    user = User(
        name=data.name,
        username=data.username.strip().lower(),
        email=str(data.email).lower(),
        location=data.location,
        hashed_password=hash_password(data.password)
    )

    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Username or Email already registered"
        )

    return user


# 2. USER LOGIN
@router.post("/login", response_model=TokenResponse)
def login_user(data: UserLogin, db: Session = Depends(get_db)):

    identifier = data.identifier.strip().lower()

    user = db.query(User).filter(
        (User.username == identifier) |
        (User.email == identifier)
    ).first()

    if not user or not verify_password(
        data.password, user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username/email or password"
        )

    token = create_access_token(user.id)

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# 3. GET LOGGED-IN USER DETAILS
@router.get("/users/me", response_model=UserResponse)
def get_user_details(
    current_user: User = Depends(get_current_user)
):
    return current_user


# 4. UPDATE USER DETAILS
@router.post("/users/update", response_model=UserResponse)
def update_user(
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    updates = data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        if value is None:
            continue

        if field == "username":
            value = value.strip().lower()

        if field == "email":
            value = str(value).lower()

        setattr(current_user, field, value)

    try:
        db.commit()
        db.refresh(current_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Username or Email already exists"
        )

    return current_user


# 5. DELETE USER
@router.delete("/users/delete")
def delete_user(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    db.delete(current_user)
    db.commit()

    return {"message": "User deleted successfully"}
