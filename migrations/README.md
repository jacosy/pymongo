# Database Migrations

This directory contains MongoDB migrations for schema changes, index creation, and data migrations.

## Migration File Naming Convention

Migration files should follow this pattern:
```
NNN_descriptive_name.py
```

Where:
- `NNN` is a sequential number (001, 002, 003, etc.)
- `descriptive_name` describes what the migration does
- Use underscores for spaces

Examples:
- `001_create_users_collection.py`
- `002_add_user_indexes.py`
- `003_migrate_user_data.py`

## Migration File Structure

Each migration file must have an `up` function and optionally a `down` function:

```python
from pymongo.database import Database

def up(db: Database):
    """Apply the migration."""
    # Create collections
    db.create_collection("my_collection")

    # Create indexes
    db.my_collection.create_index("field_name", unique=True)

    # Modify data
    db.my_collection.update_many({}, {"$set": {"new_field": "value"}})

def down(db: Database):
    """Rollback the migration (optional)."""
    db.my_collection.drop()
```

## Running Migrations

See the main README.md for migration commands.

## Writing Good Migrations

1. **Idempotent**: Migrations should be safe to run multiple times
2. **Tested**: Test migrations on a development database first
3. **Documented**: Add comments explaining what the migration does
4. **Atomic**: Each migration should do one logical thing
5. **Reversible**: Provide a `down` function when possible for rollbacks

## Examples

### Creating a Collection with Indexes

```python
def up(db: Database):
    if "products" not in db.list_collection_names():
        db.create_collection("products")

    db.products.create_index("sku", unique=True)
    db.products.create_index("category")
    db.products.create_index([("price", -1), ("created_at", -1)])
```

### Data Migration

```python
def up(db: Database):
    # Add a new field to all documents
    db.users.update_many(
        {"status": {"$exists": False}},
        {"$set": {"status": "active"}}
    )
```

### Compound Index

```python
def up(db: Database):
    db.orders.create_index(
        [("user_id", 1), ("created_at", -1)],
        name="user_orders_idx"
    )
```
