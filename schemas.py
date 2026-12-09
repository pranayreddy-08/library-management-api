from pydantic import BaseModel, Field, ConfigDict,EmailStr
from datetime import date

class BookCreate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    author: str = Field(min_length=2, max_length=100)
    total_copies: int = Field(gt=0)

class BookResponse(BookCreate):
    id: int
    available_copies: int

    model_config = ConfigDict(from_attributes=True)

class BookUpdate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    author: str = Field(min_length=2, max_length=100)
    
class UserCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    email: EmailStr = Field(max_length=150)
    password: str = Field(min_length=8, max_length=128)

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)

class BorrowCreate(BaseModel):
    book_id: int = Field(gt=0)


class BorrowResponse(BorrowCreate):
    id: int
    borrowed_date: date
    due_date: date
    returned: bool
    user_id: int
    model_config = ConfigDict(from_attributes=True)
    
class BorrowDetailResponse(BorrowResponse):
    user: UserResponse
    book: BookResponse
    
class UserLogin(BaseModel):
    email: EmailStr
    password: str