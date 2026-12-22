import os
from typing import Any, Dict, List
import requests

# Tempel Web App URL (/exec) hasil deploy Apps Script kamu di bawah ini
APPS_SCRIPT_URL = os.getenv(
    "SEBLAKIN_GAS_URL",
    "https://script.google.com/macros/s/AKfycby4GUiQV6r3m-xlgVZhvFvCRY5DUUh5EkzHlwQHJR-wFRU8nGqPzYm_Ovg6pPYwrRge/exec",
)
API_KEY = os.getenv("SEBLAKIN_GAS_KEY", "SEBLAKIN_SECRET_2026")
DEFAULT_TIMEOUT = 20    

_session = requests.Session()


class AppsScriptError(Exception):
    """Exception saat komunikasi dengan backend Google Apps Script gagal."""


def gas_get(params: Dict[str, Any]) -> Any:
    query_params = {"apiKey": API_KEY, **params}
    try:
        response = _session.get(
            APPS_SCRIPT_URL,
            params=query_params,
            timeout=DEFAULT_TIMEOUT,
            allow_redirects=True,
        )
        response.raise_for_status()
        result = response.json()
    except Exception as exc:
        raise AppsScriptError(f"Gagal GET ke Apps Script: {exc}") from exc

    if result.get("status") != "success":
        raise AppsScriptError(result.get("message", "Terjadi kesalahan pada endpoint GET."))
    return result.get("data")


def gas_post(payload: Dict[str, Any]) -> Dict[str, Any]:
    body = {"apiKey": API_KEY, **payload}
    try:
        response = _session.post(
            APPS_SCRIPT_URL,
            json=body,
            timeout=DEFAULT_TIMEOUT,
            allow_redirects=True,
        )
        response.raise_for_status()
        result = response.json()
    except Exception as exc:
        raise AppsScriptError(f"Gagal POST ke Apps Script: {exc}") from exc

    if result.get("status") != "success":
        raise AppsScriptError(result.get("message", "Terjadi kesalahan pada endpoint POST."))
    return result


def ping_server() -> Dict[str, Any]:
    """Menguji koneksi ke Google Apps Script."""
    response = _session.get(
        APPS_SCRIPT_URL,
        params={"action": "ping", "apiKey": API_KEY},
        timeout=DEFAULT_TIMEOUT,
        allow_redirects=True,
    )
    response.raise_for_status()
    return response.json()


def get_multiple_sheets(sheet_names: List[str]) -> Dict[str, List[Dict[str, Any]]]:
    """Mengambil beberapa tab sheet sekaligus dalam 1 kali HTTP GET."""
    return gas_get({"action": "getMultiple", "sheets": ",".join(sheet_names)}) or {}


def backup_spreadsheet() -> Dict[str, Any]:
    """Membuat salinan cadangan Spreadsheet di Google Drive."""
    return gas_post({"action": "backup"})