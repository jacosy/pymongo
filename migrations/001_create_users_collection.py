"""
Create users collection with indexes

This migration creates the users collection and sets up indexes
for efficient querying.
"""

from pymongo.database import Database


def up(db: Database):
    """Create users collection and indexes."""
    # Create the collection if it doesn't exist
    if "users" not in db.list_collection_names():
        db.create_collection("users")
        print("  Created 'users' collection")

    # Create indexes
    users_collection = db.users

    # Unique index on email
    users_collection.create_index("email", unique=True, name="email_unique_idx")
    print("  Created unique index on 'email'")

    # Unique index on username
    users_collection.create_index("username", unique=True, name="username_unique_idx")
    print("  Created unique index on 'username'")

    # Index on created_at for sorting
    users_collection.create_index("created_at", name="created_at_idx")
    print("  Created index on 'created_at'")

    # Compound index for common queries
    users_collection.create_index(
        [("created_at", -1), ("email", 1)],
        name="created_at_email_idx"
    )
    print("  Created compound index on 'created_at' and 'email'")


def down(db: Database):
    """Drop users collection and indexes."""
    if "users" in db.list_collection_names():
        db.users.drop()
        print("  Dropped 'users' collection")
