from fastapi import APIRouter, HTTPException, status
from typing import List
from datetime import datetime
from bson import ObjectId
from app.database import get_database
from app.models.user import UserCreate, UserUpdate, UserInDB


router = APIRouter()


def user_helper(user) -> dict:
    """Convert MongoDB document to dict."""
    return {
        "_id": str(user["_id"]),
        "email": user["email"],
        "username": user["username"],
        "full_name": user.get("full_name"),
        "created_at": user["created_at"],
        "updated_at": user["updated_at"]
    }


@router.post("/", response_model=UserInDB, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate):
    """Create a new user."""
    db = get_database()

    # Check if user already exists
    existing_user = db.users.find_one({"$or": [{"email": user.email}, {"username": user.username}]})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email or username already exists"
        )

    user_dict = user.model_dump()
    user_dict["created_at"] = datetime.utcnow()
    user_dict["updated_at"] = datetime.utcnow()

    result = db.users.insert_one(user_dict)
    created_user = db.users.find_one({"_id": result.inserted_id})

    return user_helper(created_user)


@router.get("/", response_model=List[UserInDB])
async def get_users(skip: int = 0, limit: int = 100):
    """Get all users with pagination."""
    db = get_database()
    users = []

    for user in db.users.find().skip(skip).limit(limit):
        users.append(user_helper(user))

    return users


@router.get("/{user_id}", response_model=UserInDB)
async def get_user(user_id: str):
    """Get a user by ID."""
    db = get_database()

    if not ObjectId.is_valid(user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID format"
        )

    user = db.users.find_one({"_id": ObjectId(user_id)})

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user_helper(user)


@router.put("/{user_id}", response_model=UserInDB)
async def update_user(user_id: str, user_update: UserUpdate):
    """Update a user."""
    db = get_database()

    if not ObjectId.is_valid(user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID format"
        )

    # Check if user exists
    existing_user = db.users.find_one({"_id": ObjectId(user_id)})
    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Only update fields that are provided
    update_data = {k: v for k, v in user_update.model_dump().items() if v is not None}

    if not update_data:
        return user_helper(existing_user)

    update_data["updated_at"] = datetime.utcnow()

    db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": update_data}
    )

    updated_user = db.users.find_one({"_id": ObjectId(user_id)})
    return user_helper(updated_user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: str):
    """Delete a user."""
    db = get_database()

    if not ObjectId.is_valid(user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID format"
        )

    result = db.users.delete_one({"_id": ObjectId(user_id)})

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
