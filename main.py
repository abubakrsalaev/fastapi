from fastapi import FastAPI, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List

import models
import schemas
from database import engine, get_db

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Blog Site with FastAPI")

# Templates and static files
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Home Page - List all posts
@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    posts = db.query(models.Post).order_by(models.Post.created_at.desc()).all()
    return templates.TemplateResponse("home.html", {
        "request": request,
        "posts": posts
    })

# View a single post
@app.get("/post/{post_id}", response_class=HTMLResponse)
def view_post(request: Request, post_id: int, db: Session = Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        return HTMLResponse(content="Post not found", status_code=404)
    return templates.TemplateResponse("post.html", {
        "request": request,
        "post": post
    })

# Create new post page
@app.get("/create", response_class=HTMLResponse)
def create_page(request: Request):
    return templates.TemplateResponse("create.html", {"request": request})

# Save new post
@app.post("/create")
def create_post(
    title: str = Form(...),
    content: str = Form(...),
    author: str = Form(...),
    db: Session = Depends(get_db)
):
    new_post = models.Post(title=title, content=content, author=author)
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return RedirectResponse(url="/", status_code=303)

# Edit post page
@app.get("/edit/{post_id}", response_class=HTMLResponse)
def edit_page(request: Request, post_id: int, db: Session = Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        return HTMLResponse(content="Post not found", status_code=404)
    return templates.TemplateResponse("edit.html", {"request": request, "post": post})

# Update post
@app.post("/edit/{post_id}")
def update_post(
    post_id: int,
    title: str = Form(...),
    content: str = Form(...),
    author: str = Form(...),
    db: Session = Depends(get_db)
):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        return RedirectResponse(url="/", status_code=303)
    
    post.title = title
    post.content = content
    post.author = author
    db.commit()
    return RedirectResponse(url=f"/post/{post_id}", status_code=303)

# Delete post
@app.post("/delete/{post_id}")
def delete_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if post:
        db.delete(post)
        db.commit()
    return RedirectResponse(url="/", status_code=303)

# API endpoint - JSON view
@app.get("/api/posts", response_model=List[schemas.PostResponse])
def get_posts(db: Session = Depends(get_db)):
    return db.query(models.Post).all()
