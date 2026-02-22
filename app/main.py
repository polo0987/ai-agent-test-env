from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from app.database import engine, SessionLocal
from app.models import Base, User
from app.routers import auth, tasks

app = FastAPI(title="Task Manager")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth.router)
app.include_router(tasks.router)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if not db.query(User).first():
            db.add(User(username="admin", password="admin123"))
            db.add(User(username="tester", password="test123"))
            db.commit()
    finally:
        db.close()


@app.get("/")
def root():
    return RedirectResponse(url="/login")
