# storage_client.py
import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

APP_DIRNAME = "conversor_can"
HISTORY_FILENAME = "historico.json"
BASE_DIR = Path(__file__).resolve().parent
LEGACY_HIST_FILE = BASE_DIR / HISTORY_FILENAME

def _history_path() -> Path:
    mobile_root = os.getenv("FLET_APP_STORAGE_DATA")
    if not mobile_root:
        return LEGACY_HIST_FILE

    app_dir = Path(mobile_root) / APP_DIRNAME
    app_dir.mkdir(parents=True, exist_ok=True)
    hist_file = app_dir / HISTORY_FILENAME

    if not hist_file.exists() and LEGACY_HIST_FILE.exists():
        try:
            shutil.copyfile(LEGACY_HIST_FILE, hist_file)
        except Exception:
            pass

    return hist_file

def _normalize_items(data: List[Any]) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    for item in data:
        if not isinstance(item, dict):
            continue

        normalized = dict(item)
        if "string_final" not in normalized and "string" in normalized:
            normalized["string_final"] = normalized.get("string", "")
        items.append(normalized)

    return items

def _read_file() -> List[Dict[str, Any]]:
    hist_file = _history_path()
    if not hist_file.exists():
        return []

    try:
        data = json.loads(hist_file.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            return []
        return _normalize_items(data)
    except Exception:
        return []

def _write_file(data: List[Dict[str, Any]]) -> None:
    hist_file = _history_path()
    hist_file.parent.mkdir(parents=True, exist_ok=True)

    payload = json.dumps(data or [], ensure_ascii=False, indent=2)
    tmp_file = hist_file.with_suffix(hist_file.suffix + ".tmp")
    tmp_file.write_text(payload, encoding="utf-8")

    try:
        tmp_file.replace(hist_file)
        return
    except Exception:
        try:
            shutil.copyfile(tmp_file, hist_file)
        finally:
            try:
                tmp_file.unlink(missing_ok=True)
            except Exception:
                pass

def load_history(page=None):
    return _read_file()

def save_history(page=None, data=None):
    _write_file(_normalize_items(data or []))

def append_history(page=None, fab="", modelo="", ano="", versao="", string_final=""):
    hist = _read_file()
    hist.append({
        "data_hora": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "fabricante": fab,
        "modelo": modelo,
        "ano": ano,
        "versao": versao,
        "string_final": string_final,
    })
    _write_file(hist)

# --------- CONFIG (email do técnico) ----------
def get_user_email(page=None) -> str:
    data = _read_file()
    for item in reversed(data):
        if isinstance(item, dict) and item.get("__type__") == "__config__":
            return (item.get("user_email") or "").strip()
    return ""

def set_user_email(email: str, page=None):
    email = (email or "").strip()
    data = _read_file()

    data = [x for x in data if not (isinstance(x, dict) and x.get("__type__") == "__config__")]
    data.append({"__type__": "__config__", "user_email": email})

    _write_file(data)
