from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db, engine, Base
from app.models import User
from app.schemas import (
    PostCreate, PostUpdate, PostResponse,
    UserCreate, UserResponse,
    LoginRequest, Token
)
from app.auth import authenticate_user, create_access_token, get_current_user
from app import crud

# Crear las tablas en la base de datos (si no existen)
Base.metadata.create_all(bind=engine)

# Crear instancia de FastAPI
app = FastAPI(
    title="FastAPI CRUD con JWT",
    description="API REST con autenticación JWT y operaciones CRUD sobre posts",
    version="1.0.0"
)


# ========== ENDPOINTS DE AUTENTICACIÓN ==========
@app.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED, tags=["Auth"])
def register(user: UserCreate, db: Session = Depends(get_db)):
    """Registra un nuevo usuario"""
    # Verificar si el usuario ya existe
    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El usuario ya existe"
        )
    
    return crud.create_user(db=db, user=user)


@app.post("/login", response_model=Token, tags=["Auth"])
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """Inicia sesión y devuelve un token JWT"""
    user = authenticate_user(db, login_data.username, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/me", response_model=UserResponse, tags=["Auth"])
def get_me(current_user: User = Depends(get_current_user)):
    """Obtiene información del usuario autenticado"""
    return current_user


# ========== ENDPOINTS DE POSTS (CRUD) ==========
@app.get("/posts", response_model=List[PostResponse], tags=["Posts"])
def list_posts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Lista todos los posts (requiere autenticación)"""
    posts = crud.get_posts(db, skip=skip, limit=limit)
    return posts


@app.get("/posts/{post_id}", response_model=PostResponse, tags=["Posts"])
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtiene un post por ID"""
    post = crud.get_post_by_id(db, post_id=post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post no encontrado"
        )
    return post


@app.post("/posts", response_model=PostResponse, status_code=status.HTTP_201_CREATED, tags=["Posts"])
def create_post(
    post: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Crea un nuevo post"""
    return crud.create_post(db=db, post=post, user_id=current_user.id)


@app.put("/posts/{post_id}", response_model=PostResponse, tags=["Posts"])
def update_post(
    post_id: int,
    post_update: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Actualiza un post existente"""
    # Verificar que el post existe
    existing_post = crud.get_post_by_id(db, post_id=post_id)
    if not existing_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post no encontrado"
        )
    
    # Verificar que el usuario es el dueño del post
    if existing_post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para editar este post"
        )
    
    updated_post = crud.update_post(db=db, post_id=post_id, post_update=post_update)
    return updated_post


@app.delete("/posts/{post_id}", response_model=PostResponse, tags=["Posts"])
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Eliminación lógica de un post"""
    # Verificar que el post existe
    existing_post = crud.get_post_by_id(db, post_id=post_id)
    if not existing_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post no encontrado"
        )
    
    # Verificar que el usuario es el dueño del post
    if existing_post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para eliminar este post"
        )
    
    deleted_post = crud.delete_post(db=db, post_id=post_id)
    return deleted_post


# ========== ENDPOINT RAÍZ ==========
@app.get("/", tags=["Root"])
def root():
    """Endpoint de bienvenida"""
    return {
        "message": "API FastAPI con JWT y PostgreSQL",
        "docs": "/docs",
        "endpoints": {
            "auth": ["/register", "/login", "/me"],
            "posts": ["/posts", "/posts/{id}"]
        }
    }