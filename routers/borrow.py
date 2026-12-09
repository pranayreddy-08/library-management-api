from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import date, timedelta
from database import get_db
from models import Book, User, BorrowRecord
from schemas import BorrowCreate, BorrowDetailResponse, BorrowResponse
from sqlalchemy.exc import SQLAlchemyError
from security import get_current_user,require_admin

router = APIRouter(prefix="/borrow", tags=["Borrowing"])

@router.post("/", response_model=BorrowResponse,
             status_code=status.HTTP_201_CREATED)
def borrow_book(
    data: BorrowCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
    ):

    user = db.query(User).filter(
    User.id == current_user.id
    ).with_for_update().first()
    if user is None:
        raise HTTPException(404, "User not found")

    book = db.query(Book).filter(
    Book.id == data.book_id
    ).with_for_update().first()
    if book is None:
        raise HTTPException(404, "Book not found")

    if book.available_copies <= 0:
        raise HTTPException(400, "Book unavailable")
    
    active_records = db.query(BorrowRecord).filter(
    BorrowRecord.user_id == current_user.id,
    BorrowRecord.returned == False
        )

    if active_records.count() >= 3:
        raise HTTPException(
            status_code=400,
            detail="Maximum borrowing limit reached"
        )

    existing_record = active_records.filter(
        BorrowRecord.book_id == data.book_id
    ).first()

    if existing_record:
        raise HTTPException(
            status_code=409,
            detail="You have already borrowed this book"
        )

    record = BorrowRecord(
        user_id=current_user.id,
        book_id=data.book_id,
        borrowed_date=date.today(),
        due_date=date.today() + timedelta(days=14),
        returned=False
    )

    book.available_copies -= 1

    db.add(record)
    try:
       db.commit()
    except SQLAlchemyError:
       db.rollback()
       raise HTTPException(
         status_code=500,
         detail="Database transaction failed"
        )
    db.refresh(record)

    return record

@router.patch("/{record_id}/return", response_model=BorrowResponse)
def return_book(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
    ):

    record = db.query(BorrowRecord).filter(
    BorrowRecord.id == record_id
    ).with_for_update().first()
    if record.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot return another user's book"
        )

    if record is None:
        raise HTTPException(404, "Borrow record not found")

    if record.returned:
        raise HTTPException(400, "Book already returned")

    book = db.query(Book).filter(
    Book.id == record.book_id
    ).with_for_update().first()

    record.returned = True
    book.available_copies += 1

    try:
       db.commit()
    except SQLAlchemyError:
       db.rollback()
       raise HTTPException(
         status_code=500,
         detail="Database transaction failed"
        )
    db.refresh(record)

    return record

@router.get("/user/{user_id}", response_model=list[BorrowDetailResponse])
def get_user_borrowings(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
    ):
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(403, "Access denied")

    if db.get(User, user_id) is None:
        raise HTTPException(404, "User not found")

    return db.query(BorrowRecord).filter(
        BorrowRecord.user_id == user_id
    ).all()
    
@router.get("/overdue", response_model=list[BorrowResponse])
def get_overdue_books(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
    ):
    return db.query(BorrowRecord).filter(
        BorrowRecord.due_date < date.today(),
        BorrowRecord.returned == False
    ).all()
    
@router.get("/user/{user_id}", response_model=list[BorrowDetailResponse])
def get_user_borrowings(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(404, "User not found")

    return db.query(BorrowRecord).filter(
        BorrowRecord.user_id == user_id
    ).all()