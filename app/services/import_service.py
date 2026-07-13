from pathlib import Path

SUPPORTED_EXTENSIONS = {
    ".ps1": "PowerShell",
    ".py": "Python",
    ".sh": "Bash",
    ".bat": "CMD",
    ".cmd": "CMD",
    ".sql": "SQL",
}


class ScriptImportService:
    @classmethod
    def supported_files(
        cls,
        paths: list[str],
    ) -> list[Path]:
        files: list[Path] = []

        for raw_path in paths:
            path = Path(raw_path)

            if path.is_file():
                if path.suffix.lower() in SUPPORTED_EXTENSIONS:
                    files.append(path)
                continue

            if path.is_dir():
                files.extend(
                    child
                    for child in path.rglob("*")
                    if child.is_file()
                    and child.suffix.lower() in SUPPORTED_EXTENSIONS
                )

        unique: list[Path] = []
        seen = set()

        for path in files:
            resolved = str(path.resolve()).lower()
            if resolved not in seen:
                unique.append(path)
                seen.add(resolved)

        return unique

    @staticmethod
    def to_record(path: Path) -> dict:
        try:
            code = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            code = path.read_text(
                encoding="latin-1",
                errors="replace",
            )

        return {
            "title": path.stem,
            "description": f"Importado automáticamente desde {path.name}",
            "category": path.parent.name or "Importados",
            "language": SUPPORTED_EXTENSIONS[path.suffix.lower()],
            "tags": "importado",
            "code": code,
            "is_favorite": False,
            "requires_admin": False,
        }
