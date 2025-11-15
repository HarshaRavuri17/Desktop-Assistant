# backend/auth.py
import json
from pathlib import Path

PIN_FILE = Path("backend/pin.json")

DEFAULT_PIN = "1111"

def _read_pin_store():
    if not PIN_FILE.exists():
        _write_pin(DEFAULT_PIN)
        return {"pin": DEFAULT_PIN}
    try:
        return json.loads(PIN_FILE.read_text())
    except Exception:
        return {"pin": DEFAULT_PIN}

def _write_pin(pin):
    PIN_FILE.parent.mkdir(parents=True, exist_ok=True)
    PIN_FILE.write_text(json.dumps({"pin": pin}))

def verify_pin(pin_input: str) -> bool:
    store = _read_pin_store()
    return str(pin_input).strip() == str(store.get("pin", DEFAULT_PIN))

def set_pin(new_pin: str):
    if not (isinstance(new_pin, str) and len(new_pin) == 4 and new_pin.isdigit()):
        raise ValueError("PIN must be a 4-digit string")
    _write_pin(new_pin)
    return True

def get_pin():
    return _read_pin_store().get("pin", DEFAULT_PIN)
