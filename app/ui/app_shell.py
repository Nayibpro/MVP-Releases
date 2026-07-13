from datetime import datetime

from PySide6.QtCore import QTimer, Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QMainWindow, QMessageBox,
    QStackedWidget, QVBoxLayout, QWidget
)
from app.core.paths import resource_path
from app.core.version import APP_VERSION
from app.services.supabase_service import SupabaseService
from app.services.update_service import UpdateService
from app.ui.pages.ai_assistant import AIAssistantPage
from app.ui.pages.dashboard import DashboardPage
from app.ui.pages.library import LibraryPage
from app.ui.pages.settings import SettingsPage
from app.ui.pages.simple_records import SimpleRecordsPage
from app.ui.pages.vault import VaultPage
from app.ui.widgets.header import Header
from app.ui.widgets.sidebar import Sidebar

class AppShell(QMainWindow):
    logged_out = Signal()

    def __init__(self, service: SupabaseService) -> None:
        super().__init__()
        self.service = service
        self.setWindowTitle("MVP")
        self.resize(1320, 820)
        self.setMinimumSize(1050, 680)
        self.setWindowIcon(QIcon(str(resource_path("app/resources/icons/mvp.ico"))))

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.header = Header(service.user_email)
        self.header.logout_requested.connect(self.logout)
        self.header.search_changed.connect(self.apply_search)

        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.page_requested.connect(self.navigate)

        self.stack = QStackedWidget()
        self.pages = {
            "dashboard": DashboardPage(service),
            "library": LibraryPage(service),
            "workspaces": SimpleRecordsPage(service, "workspaces", "Workspaces", True),
            "documents": SimpleRecordsPage(service, "documents", "Documentación"),
            "vault": VaultPage(service),
            "ai": AIAssistantPage(service),
            "settings": SettingsPage(service.config_service, service),
        }
        for page in self.pages.values():
            self.stack.addWidget(page)

        body_layout.addWidget(self.sidebar)
        body_layout.addWidget(self.stack, 1)

        status = QWidget()
        status.setObjectName("StatusBar")
        status_layout = QHBoxLayout(status)
        status_layout.setContentsMargins(18, 0, 18, 0)

        connection = QLabel("● Sincronizado con Supabase")
        connection.setObjectName("ConnectionStatus")
        copyright_label = QLabel(f"MVP  •  © {datetime.now().year} Nayib C.")
        copyright_label.setObjectName("CopyrightLabel")
        copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label = QLabel(f"v{APP_VERSION}")
        version_label.setObjectName("VersionLabel")

        status_layout.addWidget(connection)
        status_layout.addStretch()
        status_layout.addWidget(copyright_label)
        status_layout.addStretch()
        status_layout.addWidget(version_label)

        root.addWidget(self.header)
        root.addWidget(body, 1)
        root.addWidget(status)

        self.current_key = "dashboard"
        self.navigate("dashboard")

        if service.config_service.auto_check_updates():
            QTimer.singleShot(1800, self.check_updates_silently)

    def navigate(self, key: str) -> None:
        page = self.pages.get(key)
        if not page:
            return
        self.current_key = key
        self.stack.setCurrentWidget(page)
        self.header.search.clear()
        if key == "dashboard":
            page.refresh()
        else:
            method = getattr(page, "refresh", None)
            if callable(method):
                method()
            method = getattr(page, "reload", None)
            if callable(method):
                method()

    def apply_search(self, text: str) -> None:
        page = self.pages.get(self.current_key)
        handler = getattr(page, "apply_filter", None)
        if callable(handler):
            handler(text)

    def check_updates_silently(self) -> None:
        repository = self.service.config_service.github_repository()
        if not repository:
            return
        updater = UpdateService(repository)
        try:
            result = updater.check()
        except Exception:
            return
        if not result["available"]:
            return
        answer = QMessageBox.question(
            self,
            "Actualización disponible",
            f"MVP {result['latest_version']} está disponible.\n\n¿Descargar e instalar ahora?"
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        asset = result.get("asset")
        if not asset:
            QMessageBox.information(
                self, "Sin instalador",
                "La release no contiene un instalador .exe."
            )
            return
        try:
            installer = updater.download_installer(asset)
            updater.launch_installer(installer)
        except Exception as exc:
            QMessageBox.critical(self, "No se pudo actualizar", str(exc))

    def logout(self) -> None:
        try:
            self.service.sign_out()
        finally:
            self.logged_out.emit()
