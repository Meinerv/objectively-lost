import time
from typing import Any, Dict, List, Optional
from database.connection import gas_get, gas_post


class AppsScriptRepository:
    def __init__(self, sheet_name: str, pk_column: str = "id", cache_ttl: int = 0):
        self.sheet_name = sheet_name
        self.pk_column = pk_column
        self.cache_ttl = cache_ttl
        self._cache_data: Optional[List[Dict[str, Any]]] = None
        self._cache_timestamp: float = 0.0

    def invalidate_cache(self) -> None:
        self._cache_data = None
        self._cache_timestamp = 0.0

    def get_all(self, force_refresh: bool = False) -> List[Dict[str, Any]]:
        now = time.time()
        if (
            not force_refresh
            and self.cache_ttl > 0
            and self._cache_data is not None
            and (now - self._cache_timestamp) < self.cache_ttl
        ):
            return self._cache_data

        data = gas_get({"action": "getAll", "sheet": self.sheet_name}) or []
        if self.cache_ttl > 0:
            self._cache_data = data
            self._cache_timestamp = now
        return data

    def get_by_id(self, record_id: Any) -> Optional[Dict[str, Any]]:
        return gas_get({
            "action": "getById",
            "sheet": self.sheet_name,
            "pk": self.pk_column,
            "id": record_id,
        })

    def find_by(self, column: str, value: Any) -> List[Dict[str, Any]]:
        return gas_get({
            "action": "findBy",
            "sheet": self.sheet_name,
            "column": column,
            "value": value,
        }) or []

    def insert(self, data: Dict[str, Any]) -> Dict[str, Any]:
        res = gas_post({
            "action": "insert",
            "sheet": self.sheet_name,
            "data": data,
        })
        self.invalidate_cache()
        return res

    def bulk_insert(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        res = gas_post({
            "action": "bulkInsert",
            "sheet": self.sheet_name,
            "data": records,
        })
        self.invalidate_cache()
        return res

    def update(self, record_id: Any, data: Dict[str, Any]) -> Dict[str, Any]:
        res = gas_post({
            "action": "update",
            "sheet": self.sheet_name,
            "pk": self.pk_column,
            "id": record_id,
            "data": data,
        })
        self.invalidate_cache()
        return res

    def bulk_update(self, updates: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Format updates: [{'id': 'BHN01', 'data': {'stok': 45}}, ...]"""
        res = gas_post({
            "action": "bulkUpdate",
            "sheet": self.sheet_name,
            "pk": self.pk_column,
            "updates": updates,
        })
        self.invalidate_cache()
        return res

    def delete(self, record_id: Any) -> Dict[str, Any]:
        res = gas_post({
            "action": "delete",
            "sheet": self.sheet_name,
            "pk": self.pk_column,
            "id": record_id,
        })
        self.invalidate_cache()
        return res