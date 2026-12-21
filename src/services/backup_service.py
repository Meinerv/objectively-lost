from typing import Any, Dict
from database.connection import backup_spreadsheet


class BackupService:
    def buat_backup_cloud(self) -> Dict[str, Any]:
        """Menduplikasi Google Spreadsheet ke Google Drive dengan stempel waktu."""
        return backup_spreadsheet()