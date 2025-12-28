# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Common Commands

### Running the Application
```bash
# Development mode with auto-reload
uvicorn app.main:app --reload

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000

# With custom host/port
uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
```

### Installing Dependencies
```bash
pip install -r requirements.txt
```

### Environment Setup
```bash
# Copy example environment file and configure
cp .env.example .env
```

### Database Migrations
```bash
# Check migration status
python migrate.py status

# Run all pending migrations
python migrate.py run

# Preview migrations without applying
python migrate.py dry-run

# Rollback the last migration
python migrate.py rollback
```

## Architecture Overview

### Application Lifecycle
The FastAPI application uses the `lifespan` context manager pattern (defined in `app/main.py`) to manage MongoDB connections:
- **Startup**: `connect_to_mongo()` establishes MongoDB connection
- **Shutdown**: `close_mongo_connection()` closes the connection gracefully

The MongoDB client is stored as a singleton in `app/database.py` and accessed via `get_database()`.

### Database Connection Pattern
- **Connection management**: `app/database.py` maintains a single `MongoDB` class instance with `client` and `database` attributes
- **Accessing the database**: Import and call `get_database()` in routers to get the current database instance
- **Collection access**: Use `get_database().collection_name` to access collections (e.g., `db.users`)

### Models Structure
The application uses Pydantic models in `app/models/` for request/response validation:
- **`UserBase`**: Base model with common fields
- **`UserCreate`**: Request model for creating resources
- **`UserUpdate`**: Request model for updating resources (all fields optional)
- **`UserInDB`**: Response model representing the database document (includes `_id`, timestamps)

When adding new resources, follow this pattern in `app/models/`.

### Router Pattern
Routers in `app/routers/` follow a standard CRUD pattern:
1. Import models from `app/models/`
2. Import `get_database` from `app/database`
3. Create helper function to convert MongoDB documents (with ObjectId) to dict
4. Implement CRUD endpoints using standard HTTP methods and status codes
5. Register router in `app/main.py` with `app.include_router()`

**ObjectId handling**: Always validate user-provided IDs with `ObjectId.is_valid()` before querying to avoid errors.

### Configuration
Settings are managed via `pydantic_settings` in `app/config.py`:
- Automatically loads from `.env` file
- Access settings via the `settings` singleton
- Environment variables override defaults

### Adding New Resources
To add a new resource (e.g., "posts"):
1. Create model file: `app/models/post.py` with Base, Create, Update, and InDB classes
2. Create router file: `app/routers/posts.py` with CRUD endpoints
3. Add timestamps (`created_at`, `updated_at`) in create/update operations
4. Register router in `app/main.py`: `app.include_router(posts.router, prefix="/api/v1/posts", tags=["posts"])`

### MongoDB Document Helpers
Each router should have a helper function (e.g., `user_helper()`) that converts MongoDB documents to dicts:
- Converts ObjectId to string for JSON serialization
- Ensures all required fields are present
- Used in all endpoints that return database documents

### Database Migrations System
The project uses a custom migration system located in `migrations/` to manage database schema changes:

**Migration tracking**: The system tracks applied migrations in a `_migrations` collection in MongoDB.

**Migration files**: Each migration is a Python file in `migrations/` with:
- Naming convention: `NNN_descriptive_name.py` (e.g., `001_create_users_collection.py`)
- Required `up(db)` function that applies the migration
- Optional `down(db)` function for rollbacks

**Migration runner**: The `MigrationRunner` class in `migrations/migration_runner.py`:
- Loads migration files dynamically
- Runs pending migrations in order (sorted by filename)
- Tracks which migrations have been applied
- Supports rollback of the last applied migration

**CLI tool**: `migrate.py` provides commands to manage migrations:
- `status`: Shows which migrations are applied/pending
- `run`: Applies all pending migrations
- `dry-run`: Shows what would be applied without making changes
- `rollback`: Reverts the last applied migration

**Writing migrations**:
1. Create a new file: `migrations/NNN_description.py` (increment NNN)
2. Define `up(db)` function to apply changes
3. Optionally define `down(db)` function for rollback
4. Use `db.collection_name` to access collections
5. Common operations: `create_collection()`, `create_index()`, `update_many()`

**Migration best practices**:
- Migrations should be idempotent (safe to run multiple times)
- Check if collections/indexes exist before creating them
- Always run `python migrate.py status` before and after migrations
- Test migrations on development database first
- Create one migration per logical change (collection creation, index addition, data migration)
