"""
Example data migration

This is an example of how to write a data migration.
You can modify existing documents, populate new fields, etc.
"""

from pymongo.database import Database
from datetime import datetime


def up(db: Database):
    """Example: Add a new field to existing users."""
    # This is just an example - you would uncomment and modify as needed

    # Example 1: Add a new field to all documents
    # result = db.users.update_many(
    #     {},  # Match all documents
    #     {"$set": {"is_active": True}}
    # )
    # print(f"  Updated {result.modified_count} users with 'is_active' field")

    # Example 2: Migrate data based on conditions
    # db.users.update_many(
    #     {"created_at": {"$lt": datetime(2024, 1, 1)}},
    #     {"$set": {"legacy_user": True}}
    # )

    print("  Example data migration (no changes made)")


def down(db: Database):
    """Rollback the data migration."""
    # Example rollback
    # db.users.update_many(
    #     {},
    #     {"$unset": {"is_active": ""}}
    # )

    print("  Example data migration rollback (no changes made)")
