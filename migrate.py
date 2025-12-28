#!/usr/bin/env python3
"""
Database Migration CLI

Usage:
    python migrate.py run        # Run all pending migrations
    python migrate.py status     # Show migration status
    python migrate.py rollback   # Rollback the last migration
    python migrate.py dry-run    # Show what would be run without applying
"""

import sys
from pymongo import MongoClient
from migrations.migration_runner import MigrationRunner
from app.config import settings


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    command = sys.argv[1]

    # Connect to MongoDB
    client = MongoClient(settings.mongodb_url)
    db = client[settings.mongodb_db_name]

    # Create migration runner
    runner = MigrationRunner(db)

    try:
        if command == "run":
            runner.run_migrations(dry_run=False)
        elif command == "dry-run":
            runner.run_migrations(dry_run=True)
        elif command == "status":
            runner.show_status()
        elif command == "rollback":
            runner.rollback_last()
        else:
            print(f"Unknown command: {command}")
            print(__doc__)
            sys.exit(1)
    finally:
        client.close()


if __name__ == "__main__":
    main()
