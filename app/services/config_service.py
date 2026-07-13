import json
from dataclasses import asdict, dataclass
from pathlib import Path

import keyring

from app.core.paths import app_data_dir


SERVICE_NAME = "MVP"
OPENAI_KEY_NAME = "openai_api_key"


@dataclass
class AppConfig:
    openai_model: str = "gpt-5-mini"
    github_repository: str = ""
    auto_check_updates: bool = True
    configured: bool = False


class ConfigService:
    """
    Preferencias no sensibles:
        %APPDATA%\\MVP\\config.json

    OpenAI API Key:
        Windows Credential Manager

    Supabase está integrado en app/core/backend_config.py y no es editable
    desde la interfaz.
    """

    def __init__(self) -> None:
        self.path: Path = app_data_dir() / "config.json"
        self.config = self._load()

    def _load(self) -> AppConfig:
        if not self.path.exists():
            return AppConfig()

        try:
            data = json.loads(
                self.path.read_text(encoding="utf-8")
            )
            return AppConfig(
                openai_model=str(
                    data.get("openai_model", "gpt-5-mini")
                ).strip() or "gpt-5-mini",
                github_repository=str(
                    data.get("github_repository", "")
                ).strip(),
                auto_check_updates=bool(
                    data.get("auto_check_updates", True)
                ),
                configured=bool(
                    data.get("configured", False)
                ),
            )
        except (OSError, ValueError, TypeError):
            return AppConfig()

    def save(
        self,
        openai_key: str = "",
        openai_model: str = "gpt-5-mini",
        github_repository: str = "",
        auto_check_updates: bool = True,
    ) -> None:
        openai_key = openai_key.strip()
        openai_model = openai_model.strip() or "gpt-5-mini"
        github_repository = github_repository.strip().strip("/")

        if github_repository and "/" not in github_repository:
            raise ValueError(
                "El repositorio debe escribirse como propietario/repositorio."
            )

        self.config = AppConfig(
            openai_model=openai_model,
            github_repository=github_repository,
            auto_check_updates=auto_check_updates,
            configured=True,
        )

        self.path.write_text(
            json.dumps(
                asdict(self.config),
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        if openai_key:
            keyring.set_password(
                SERVICE_NAME,
                OPENAI_KEY_NAME,
                openai_key,
            )
        else:
            self.delete_openai_key()

    def is_ready(self) -> bool:
        return self.config.configured

    def openai_key(self) -> str:
        return (
            keyring.get_password(
                SERVICE_NAME,
                OPENAI_KEY_NAME,
            )
            or ""
        )

    def openai_model(self) -> str:
        return self.config.openai_model or "gpt-5-mini"

    def github_repository(self) -> str:
        return self.config.github_repository

    def auto_check_updates(self) -> bool:
        return self.config.auto_check_updates

    def delete_openai_key(self) -> None:
        try:
            keyring.delete_password(
                SERVICE_NAME,
                OPENAI_KEY_NAME,
            )
        except keyring.errors.PasswordDeleteError:
            pass

    def reset(self) -> None:
        self.delete_openai_key()

        if self.path.exists():
            self.path.unlink()

        self.config = AppConfig()
