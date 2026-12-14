
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    location: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=8)


class UserLogin(BaseModel):
    identifier: str
    password: str


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2)
    username: str | None = Field(default=None, min_length=3)
    email: EmailStr | None = None
    location: str | None = None


class UserResponse(BaseModel):
    id: int
    name: str
    username: str
    email: EmailStr
    location: str

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
