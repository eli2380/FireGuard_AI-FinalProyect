"""
Package app.bot - FIREGUARD AI Marie Curie Assistant.
"""
import os
import shutil

# Self-healing guard: si assistant_service.py fue vaciado accidentalmente por un editor, restaurar del backup
_dir = os.path.dirname(os.path.abspath(__file__))
_svc_path = os.path.join(_dir, "assistant_service.py")
_bak_path = os.path.join(_dir, "assistant_service_backup.py")

if (not os.path.exists(_svc_path) or os.path.getsize(_svc_path) == 0) and os.path.exists(_bak_path) and os.path.getsize(_bak_path) > 0:
    shutil.copyfile(_bak_path, _svc_path)

def __getattr__(name: str):
    if name == "ask_fireguard_assistant":
        from app.bot.assistant_service import ask_fireguard_assistant
        return ask_fireguard_assistant
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")

__all__ = ["ask_fireguard_assistant"]
