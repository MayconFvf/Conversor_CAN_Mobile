# storage.py
import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

APP_DIRNAME = "conversor_can"
HISTORY_FILENAME = "historico.json"

def _get_flet_storage_dir() -> Optional[Path]:
    # Em builds (APK), o Flet define esse caminho
    p = os.getenv("FLET_APP_STORAGE_DATA")
    if p:
        return Path(p)
    return None

def get_app_dir() -> Path:
    base = _get_flet_storage_dir() or Path.home()
    app_dir = base / APP_DIRNAME
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir

def history_path() -> Path:
    return get_app_dir() / HISTORY_FILENAME

def debug_paths() -> Dict[str, str]:
    """Útil para debug no app (mostrar onde está salvando)."""
    return {
        "FLET_APP_STORAGE_DATA": os.getenv("FLET_APP_STORAGE_DATA", ""),
        "app_dir": str(get_app_dir()),
        "history_path": str(history_path()),
        "exists": str(history_path().exists()),
    }

def _safe_write_text(path: Path, text: str, encoding: str = "utf-8") -> None:
    """
    Escrita segura e compatível:
    - grava em tmp
    - tenta rename/replace
    - se falhar, faz copy e remove tmp
    """
    path.parent.mkdir(parents=True, exist_ok=True)

    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding=encoding)

    # tenta replace (mais rápido)
    try:
        tmp.replace(path)
        return
    except Exception:
        # fallback: copia e apaga tmp
        try:
            shutil.copyfile(tmp, path)
        finally:
            try:
                tmp.unlink(missing_ok=True)
            except Exception:
                pass

def load_history() -> List[Dict[str, Any]]:
    p = history_path()
    if not p.exists():
        return []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        # se o json quebrou, tenta recuperar do tmp
        tmp = p.with_suffix(p.suffix + ".tmp")
        if tmp.exists():
            try:
                data = json.loads(tmp.read_text(encoding="utf-8"))
                return data if isinstance(data, list) else []
            except Exception:
                pass
        return []

def append_history(fab: str, modelo: str, ano: str, versao: str, string_final: str) -> None:
    data_hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    item = {
        "data_hora": data_hora,
        "fabricante": fab,
        "modelo": modelo,
        "ano": ano,
        "versao": versao,
        "string": string_final,
    }

    hist = load_history()
    hist.append(item)

    payload = json.dumps(hist, ensure_ascii=False, indent=2)
    _safe_write_text(history_path(), payload, encoding="utf-8")
