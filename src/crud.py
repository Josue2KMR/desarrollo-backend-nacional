from sqlalchemy.orm import Session
from app.models import Post, User
from app.schemas import PostCreate, PostUpdate, UserCreate
from app.auth import get_password_hash

# ========== USERS CRUD ==========
def create_user(db: Session, user: UserCreate):
    """Crea un nuevo usuario"""
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_username(db: Session, username: str):
    """Obtiene un usuario por username"""
    return db.query(User).filter(User.username == username).first()


# ========== POSTS CRUD ==========
def get_posts(db: Session, skip: int = 0, limit: int = 100):
    """Lista todos los posts no eliminados"""
    return db.query(Post).filter(Post.is_deleted == False).offset(skip).limit(limit).all()


def get_post_by_id(db: Session, post_id: int):
    """Obtiene un post por ID"""
    return db.query(Post).filter(Post.id == post_id, Post.is_deleted == False).first()


def create_post(db: Session, post: PostCreate, user_id: int):
    """Crea un nuevo post"""
    db_post = Post(
        title=post.title,
        content=post.content,
        user_id=user_id
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


def update_post(db: Session, post_id: int, post_update: PostUpdate):
    """Actualiza un post existente"""
    db_post = db.query(Post).filter(Post.id == post_id, Post.is_deleted == False).first()
    if not db_post:
        return None
    
    if post_update.title is not None:
        db_post.title = post_update.title
    if post_update.content is not None:
        db_post.content = post_update.content
    
    db.commit()
    db.refresh(db_post)
    return db_post


def delete_post(db: Session, post_id: int):
    """Eliminación lógica de un post"""
    db_post = db.query(Post).filter(Post.id == post_id, Post.is_deleted == False).first()
    if not db_post:
        return None
    
    db_post.is_deleted = True
    db.commit()
    return db_post