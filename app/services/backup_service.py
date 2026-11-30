import sqlite3
from pathlib import Path
from datetime import datetime

from app.core.config import DATABASE_URL


class BackupService:

    def __init__(self):
        self.backup_dir = Path("backups")
        self.backup_dir.mkdir(exist_ok=True)

    def create_backup(self):

        database_url = DATABASE_URL

        if not database_url.startswith("sqlite:///"):
            raise ValueError("This backup service supports SQLite only.")

        database_path = Path(
            database_url.replace("sqlite:///", "", 1)
        )

        if not database_path.exists():
            raise FileNotFoundError("Database file not found.")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        backup_path = self.backup_dir / (
            f"career_copilot_backup_{timestamp}.db"
        )

        with sqlite3.connect(database_path) as source:
            with sqlite3.connect(backup_path) as destination:
                source.backup(destination)

        return backup_path