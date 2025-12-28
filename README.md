# FastAPI + MongoDB Application

A FastAPI application with MongoDB integration using pymongo.

## Prerequisites

- Python 3.8+
- MongoDB (local or remote instance)

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your MongoDB connection details
```

3. Run database migrations:
```bash
# Check migration status
python migrate.py status

# Run all pending migrations
python migrate.py run
```

4. Run the application:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the application is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   ├── database.py          # MongoDB connection management
│   ├── models/              # Pydantic models
│   │   └── user.py
│   └── routers/             # API routes
│       └── users.py
├── migrations/              # Database migrations
│   ├── migration_runner.py  # Migration management system
│   ├── 001_create_users_collection.py
│   └── README.md            # Migration documentation
├── migrate.py               # Migration CLI tool
├── .env.example             # Example environment variables
├── .gitignore
├── requirements.txt
└── README.md
```

## Database Migrations

This project uses a custom migration system to manage MongoDB schema changes, indexes, and data migrations.

### Migration Commands

```bash
# Check which migrations have been applied
python migrate.py status

# Run all pending migrations
python migrate.py run

# Preview what would be run (without applying)
python migrate.py dry-run

# Rollback the last migration
python migrate.py rollback
```

### Creating a New Migration

1. Create a new file in `migrations/` following the naming convention:
   ```
   migrations/NNN_description.py
   ```
   Where `NNN` is the next sequential number (e.g., `003_add_posts_collection.py`)

2. Define the migration functions:
   ```python
   from pymongo.database import Database

   def up(db: Database):
       """Apply the migration."""
       # Create collection
       if "posts" not in db.list_collection_names():
           db.create_collection("posts")

       # Create indexes
       db.posts.create_index("user_id")
       db.posts.create_index("created_at")

   def down(db: Database):
       """Rollback the migration (optional)."""
       db.posts.drop()
   ```

3. Run the migration:
   ```bash
   python migrate.py run
   ```

See `migrations/README.md` for more details and examples.

## API Endpoints

### Users

- `POST /api/v1/users/` - Create a new user
- `GET /api/v1/users/` - Get all users (with pagination)
- `GET /api/v1/users/{user_id}` - Get a specific user
- `PUT /api/v1/users/{user_id}` - Update a user
- `DELETE /api/v1/users/{user_id}` - Delete a user

## Example Usage

Create a user:
```bash
curl -X POST "http://localhost:8000/api/v1/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "johndoe",
    "full_name": "John Doe"
  }'
```
