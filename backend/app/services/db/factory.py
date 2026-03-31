from app.services.db.base import DatabaseService
from app.services.db.sqlite import SQLiteService


def get_db_service() -> DatabaseService:
    # Swap this return value to change DB backend
    return SQLiteService()