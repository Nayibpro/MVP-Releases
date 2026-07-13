import json
import os
import subprocess
import tempfile
import urllib.request
from pathlib import Path

from app.core.version import APP_VERSION


class UpdateService:
    def __init__(self, repository: str) -> None:
        self.repository = repository.strip().strip("/")

    @staticmethod
    def _version_tuple(value: str) -> tuple[int, ...]:
        value = value.lower().lstrip("v")
        parts = []
        for part in value.split("."):
            digits = "".join(character for character in part if character.isdigit())
            parts.append(int(digits or 0))
        return tuple(parts)

    def configured(self) -> bool:
        return "/" in self.repository and len(self.repository.split("/", 1)[0]) > 0

    def latest_release(self) -> dict:
        if not self.configured():
            raise RuntimeError(
                "Configura el repositorio como propietario/repositorio."
            )

        url = f"https://api.github.com/repos/{self.repository}/releases/latest"
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "MVP-Desktop-Updater",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )

        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))

    def check(self) -> dict:
        release = self.latest_release()
        tag = str(release.get("tag_name", "")).strip()
        available = self._version_tuple(tag) > self._version_tuple(APP_VERSION)

        setup_asset = None
        for asset in release.get("assets", []) or []:
            name = str(asset.get("name", "")).lower()
            if name.endswith(".exe") and ("setup" in name or "installer" in name):
                setup_asset = asset
                break

        return {
            "available": available,
            "current_version": APP_VERSION,
            "latest_version": tag or "desconocida",
            "release_name": release.get("name") or tag,
            "notes": release.get("body") or "",
            "html_url": release.get("html_url") or "",
            "asset": setup_asset,
        }

    def download_installer(self, asset: dict) -> Path:
        url = asset.get("browser_download_url")
        name = asset.get("name") or "MVP-Setup.exe"

        if not url:
            raise RuntimeError(
                "La versión no contiene un instalador descargable."
            )

        destination = Path(tempfile.gettempdir()) / name
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "MVP-Desktop-Updater"},
        )

        with urllib.request.urlopen(request, timeout=120) as response:
            destination.write_bytes(response.read())

        return destination

    @staticmethod
    def launch_installer(path: Path) -> None:
        if os.name != "nt":
            raise RuntimeError(
                "La instalación automática solo está disponible en Windows."
            )

        subprocess.Popen(
            [str(path)],
            close_fds=True,
        )
