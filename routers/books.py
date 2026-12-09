from fastapi import APIRouter, Depends, status,HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Book,BorrowRecord
from schemas import BookCreate, BookResponse,BookUpdate
from security import require_admin
router = APIRouter(prefix="/books", tags=["Books"])

@router.post("/", response_model=BookResponse,
             status_code=status.HTTP_201_CREATED)
def create_book(
    book: BookCreate,
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
    ):

    new_book = Book(
        **book.model_dump(),
        available_copies=book.total_copies
    )

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book

@router.get("/", response_model=list[BookResponse])
def get_books(db: Session = Depends(get_db)):
    return db.query(Book).all()


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.get(Book, book_id)

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@router.put("/{book_id}", response_model=BookResponse)
def update_book(
    book_id: int,
    updated_book: BookUpdate,
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
):
    book = db.get(Book, book_id)

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    book.title = updated_book.title
    book.author = updated_book.author

    db.commit()
    db.refresh(book)

    return book

@router.get("/available", response_model=list[BookResponse])
def get_available_books(db: Session = Depends(get_db)):
    return db.query(Book).filter(
        Book.available_copies > 0
    ).all()

@router.delete("/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book = db.get(Book, book_id)

    if book is None:
        raise HTTPException(404, "Book not found")

    record = db.query(BorrowRecord).filter(
        BorrowRecord.book_id == book_id
    ).first()

    if record:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete book with borrowing history"
        )

    db.delete(book)
    db.commit()

    return {"message": "Book deleted successfully"}
