from __future__ import annotations

import json
import py_compile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def validate_json_files() -> list[str]:
    errors: list[str] = []
    for folder in ("workflows", "samples"):
        for path in sorted((ROOT / folder).glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"{path.relative_to(ROOT)}: invalid JSON: {exc}")
                continue

            if folder == "workflows":
                required = {"name", "nodes", "connections"}
                missing = required.difference(data)
                if missing:
                    errors.append(
                        f"{path.relative_to(ROOT)}: missing workflow keys {sorted(missing)}"
                    )
                if not isinstance(data.get("nodes"), list) or not data.get("nodes"):
                    errors.append(f"{path.relative_to(ROOT)}: workflow must contain nodes")
    return errors


def validate_python() -> list[str]:
    errors: list[str] = []
    for path in [ROOT / "mock-api" / "app.py"]:
        try:
            py_compile.compile(str(path), doraise=True)
        except Exception as exc:
            errors.append(f"{path.relative_to(ROOT)}: Python compile failure: {exc}")
    return errors


def main() -> int:
    errors = validate_json_files() + validate_python()
    if errors:
        print("Validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Validation passed.")
    print(f"Validated {len(list((ROOT / 'workflows').glob('*.json')))} workflow files.")
    print(f"Validated {len(list((ROOT / 'samples').glob('*.json')))} sample files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
