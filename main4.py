from fastapi import FastAPI
from database import Base, engine
import models
from routers import books,users,borrow

app = FastAPI()


app.include_router(books.router)
app.include_router(users.router)
app.include_router(borrow.router)
