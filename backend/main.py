from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from sqlalchemy.orm import Session

from jose import JWTError, jwt

from datetime import datetime, timedelta, timezone

from .database import engine, Base, get_db
from .models import User, ChatMessage
from .schemas import UserCreate, UserResponse, UserLogin
from .auth import hash_password, verify_password


# ============================================================
# CONFIGURATION
# ============================================================

SECRET_KEY = "medassist-ai-secret-key-change-this-later"

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 60


# ============================================================
# DATABASE
# ============================================================

Base.metadata.create_all(bind=engine)


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="MedAssist AI Backend",
    description="Backend API for MedAssist AI healthcare assistant",
    version="1.0.0"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# ============================================================
# JWT AUTHENTICATION
# ============================================================

bearer_scheme = HTTPBearer()


def create_access_token(data: dict):

    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({
        "exp": expire
    })

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


# ============================================================
# BASIC ROUTES
# ============================================================

@app.get("/")
def root():

    return {
        "message": "MedAssist AI Backend is running"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


@app.get("/database-test")
def database_test():

    return {
        "database": "connected",
        "tables": [
            "users",
            "chat_messages"
        ]
    }


# ============================================================
# REGISTER USER
# ============================================================

@app.post("/register")
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):

    # --------------------------------------------------------
    # Check existing email
    # --------------------------------------------------------

    existing_user = (
        db.query(User)
        .filter(User.email == user.email)
        .first()
    )

    if existing_user:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )


    # --------------------------------------------------------
    # Hash password
    # --------------------------------------------------------

    hashed_password = hash_password(
        user.password
    )


    # --------------------------------------------------------
    # Create user
    # --------------------------------------------------------

    new_user = User(
        name=user.name,
        email=user.email,
        password_hash=hashed_password
    )

    db.add(new_user)

    db.commit()

    db.refresh(new_user)


    return {
        "message": "User registered successfully",

        "user": {
            "id": new_user.id,
            "name": new_user.name,
            "email": new_user.email
        }
    }


# ============================================================
# LOGIN USER
# ============================================================

@app.post("/login")
def login_user(
    user: UserLogin,
    db: Session = Depends(get_db)
):

    # --------------------------------------------------------
    # Find user
    # --------------------------------------------------------

    db_user = (
        db.query(User)
        .filter(User.email == user.email)
        .first()
    )

    if not db_user:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )


    # --------------------------------------------------------
    # Verify password
    # --------------------------------------------------------

    if not verify_password(
        user.password,
        db_user.password_hash
    ):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )


    # --------------------------------------------------------
    # Create JWT token
    # --------------------------------------------------------

    access_token = create_access_token(
        data={
            "sub": str(db_user.id),
            "email": db_user.email
        }
    )


    return {
        "message": "Login successful",

        "access_token": access_token,

        "token_type": "bearer",

        "user": {
            "id": db_user.id,
            "name": db_user.name,
            "email": db_user.email
        }
    }


# ============================================================
# GET CURRENT USER
# ============================================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    ),

    db: Session = Depends(get_db)
):

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,

        detail="Could not validate credentials",

        headers={
            "WWW-Authenticate": "Bearer"
        }
    )


    try:

        token = credentials.credentials


        payload = jwt.decode(
            token,

            SECRET_KEY,

            algorithms=[
                ALGORITHM
            ]
        )


        user_id = payload.get("sub")


        if user_id is None:

            raise credentials_exception


    except (
        JWTError,
        ValueError
    ):

        raise credentials_exception


    # --------------------------------------------------------
    # Find user in database
    # --------------------------------------------------------

    user = (
        db.query(User)
        .filter(
            User.id == int(user_id)
        )
        .first()
    )


    if user is None:

        raise credentials_exception


    return user


# ============================================================
# CURRENT USER PROFILE
# ============================================================

@app.get(
    "/me",
    response_model=UserResponse
)
def get_my_profile(
    current_user: User = Depends(
        get_current_user
    )
):

    return current_user


# ============================================================
# PROTECTED ROUTE
# ============================================================

@app.get("/protected")
def protected_route(
    current_user: User = Depends(
        get_current_user
    )
):

    return {
        "message": "You are authenticated!",

        "user": current_user.email
    }


# ============================================================
# CHAT HISTORY
# ============================================================


# ============================================================
# SAVE CHAT
# ============================================================

@app.post("/chat/save")
def save_chat(

    question: str,

    answer: str,

    current_user: User = Depends(
        get_current_user
    ),

    db: Session = Depends(get_db)
):

    # --------------------------------------------------------
    # Create chat message
    # --------------------------------------------------------

    chat = ChatMessage(

        user_id=current_user.id,

        question=question,

        answer=answer

    )


    db.add(chat)

    db.commit()

    db.refresh(chat)


    return {

        "message": "Chat saved successfully",

        "chat_id": chat.id

    }


# ============================================================
# GET CHAT HISTORY
# ============================================================

@app.get("/chat/history")
def get_chat_history(

    current_user: User = Depends(
        get_current_user
    ),

    db: Session = Depends(get_db)

):

    # --------------------------------------------------------
    # IMPORTANT:
    #
    # Only retrieve chats belonging to
    # the currently authenticated user.
    # --------------------------------------------------------

    chats = (

        db.query(ChatMessage)

        .filter(
            ChatMessage.user_id == current_user.id
        )

        .order_by(
            ChatMessage.created_at.desc()
        )

        .all()

    )


    return {

        "history": [

            {

                "id": chat.id,

                "question": chat.question,

                "answer": chat.answer,

                "created_at": (
                    chat.created_at.isoformat()
                    if chat.created_at
                    else None
                )

            }

            for chat in chats

        ]

    }


# ============================================================
# DELETE SINGLE CHAT
# ============================================================

@app.delete("/chat/{chat_id}")
def delete_chat(

    chat_id: int,

    current_user: User = Depends(
        get_current_user
    ),

    db: Session = Depends(get_db)

):

    # --------------------------------------------------------
    # Find chat belonging to current user
    # --------------------------------------------------------

    chat = (

        db.query(ChatMessage)

        .filter(

            ChatMessage.id == chat_id,

            ChatMessage.user_id == current_user.id

        )

        .first()

    )


    if chat is None:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND,

            detail="Chat not found"

        )


    # --------------------------------------------------------
    # Delete
    # --------------------------------------------------------

    db.delete(chat)

    db.commit()


    return {

        "message": "Chat deleted successfully",

        "chat_id": chat_id

    }


# ============================================================
# CLEAR ALL CHAT HISTORY
# ============================================================

@app.delete("/chat/clear")
def clear_chat_history(

    current_user: User = Depends(
        get_current_user
    ),

    db: Session = Depends(get_db)

):

    # --------------------------------------------------------
    # Delete ONLY current user's chats
    # --------------------------------------------------------

    deleted_count = (

        db.query(ChatMessage)

        .filter(
            ChatMessage.user_id == current_user.id
        )

        .delete(
            synchronize_session=False
        )

    )


    db.commit()


    return {

        "message": "Chat history cleared successfully",

        "deleted_count": deleted_count

    }