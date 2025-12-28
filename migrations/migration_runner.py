"""
MongoDB Migration Runner

This module handles running database migrations in order and tracking
which migrations have been applied.
"""

import importlib.util
import sys
from pathlib import Path
from typing import List, Callable
from datetime import datetime
from pymongo.database import Database


class Migration:
    """Base class for migrations."""

    def __init__(self, name: str, filepath: Path):
        self.name = name
        self.filepath = filepath

    def up(self, db: Database):
        """Apply the migration."""
        raise NotImplementedError("Migration must implement up() method")

    def down(self, db: Database):
        """Rollback the migration (optional)."""
        pass


class MigrationRunner:
    """Runs database migrations."""

    MIGRATIONS_COLLECTION = "_migrations"

    def __init__(self, db: Database, migrations_dir: str = "migrations"):
        self.db = db
        self.migrations_dir = Path(migrations_dir)
        self._ensure_migrations_collection()

    def _ensure_migrations_collection(self):
        """Ensure the migrations tracking collection exists."""
        if self.MIGRATIONS_COLLECTION not in self.db.list_collection_names():
            self.db.create_collection(self.MIGRATIONS_COLLECTION)
            self.db[self.MIGRATIONS_COLLECTION].create_index("name", unique=True)

    def _get_applied_migrations(self) -> set:
        """Get set of migration names that have been applied."""
        applied = self.db[self.MIGRATIONS_COLLECTION].find({}, {"name": 1})
        return {m["name"] for m in applied}

    def _mark_migration_applied(self, name: str):
        """Mark a migration as applied."""
        self.db[self.MIGRATIONS_COLLECTION].insert_one({
            "name": name,
            "applied_at": datetime.utcnow()
        })

    def _mark_migration_reverted(self, name: str):
        """Mark a migration as reverted."""
        self.db[self.MIGRATIONS_COLLECTION].delete_one({"name": name})

    def _load_migration_file(self, filepath: Path) -> Callable:
        """Dynamically load a migration file and return its up/down functions."""
        spec = importlib.util.spec_from_file_location(filepath.stem, filepath)
        module = importlib.util.module_from_spec(spec)
        sys.modules[filepath.stem] = module
        spec.loader.exec_module(module)
        return module

    def _get_migration_files(self) -> List[Path]:
        """Get all migration files sorted by name."""
        migrations = sorted(self.migrations_dir.glob("*.py"))
        # Exclude __init__.py and migration_runner.py
        migrations = [
            m for m in migrations
            if m.name not in ["__init__.py", "migration_runner.py"]
        ]
        return migrations

    def get_pending_migrations(self) -> List[Path]:
        """Get list of migrations that haven't been applied yet."""
        applied = self._get_applied_migrations()
        all_migrations = self._get_migration_files()
        return [m for m in all_migrations if m.stem not in applied]

    def run_migrations(self, dry_run: bool = False):
        """Run all pending migrations."""
        pending = self.get_pending_migrations()

        if not pending:
            print("No pending migrations to run.")
            return

        print(f"Found {len(pending)} pending migration(s):")
        for migration_file in pending:
            print(f"  - {migration_file.stem}")

        if dry_run:
            print("\nDry run mode - no migrations were applied.")
            return

        print("\nApplying migrations...")
        for migration_file in pending:
            try:
                print(f"\nRunning: {migration_file.stem}")
                module = self._load_migration_file(migration_file)

                if not hasattr(module, "up"):
                    print(f"  WARNING: {migration_file.stem} has no 'up' function, skipping")
                    continue

                # Run the migration
                module.up(self.db)

                # Mark as applied
                self._mark_migration_applied(migration_file.stem)
                print(f"  ✓ Applied successfully")

            except Exception as e:
                print(f"  ✗ Failed: {e}")
                raise Exception(f"Migration {migration_file.stem} failed: {e}")

        print(f"\n✓ All migrations completed successfully!")

    def rollback_last(self):
        """Rollback the last applied migration."""
        applied = list(self.db[self.MIGRATIONS_COLLECTION].find().sort("applied_at", -1).limit(1))

        if not applied:
            print("No migrations to rollback.")
            return

        last_migration = applied[0]
        migration_name = last_migration["name"]
        migration_file = self.migrations_dir / f"{migration_name}.py"

        if not migration_file.exists():
            print(f"Migration file {migration_file} not found!")
            return

        print(f"Rolling back: {migration_name}")

        try:
            module = self._load_migration_file(migration_file)

            if hasattr(module, "down"):
                module.down(self.db)
                self._mark_migration_reverted(migration_name)
                print(f"✓ Rolled back successfully")
            else:
                print(f"WARNING: {migration_name} has no 'down' function")

        except Exception as e:
            print(f"✗ Rollback failed: {e}")
            raise

    def show_status(self):
        """Show migration status."""
        applied = self._get_applied_migrations()
        all_migrations = self._get_migration_files()

        print("Migration Status:")
        print("-" * 60)

        for migration_file in all_migrations:
            status = "✓ Applied" if migration_file.stem in applied else "✗ Pending"

            if migration_file.stem in applied:
                doc = self.db[self.MIGRATIONS_COLLECTION].find_one({"name": migration_file.stem})
                applied_at = doc["applied_at"].strftime("%Y-%m-%d %H:%M:%S")
                print(f"{status:12} {migration_file.stem:40} ({applied_at})")
            else:
                print(f"{status:12} {migration_file.stem}")

        print("-" * 60)
        print(f"Total: {len(all_migrations)} | Applied: {len(applied)} | Pending: {len(all_migrations) - len(applied)}")
