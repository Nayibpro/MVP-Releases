import ctypes
import sys
import truststore

truststore.inject_into_ssl()

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from app.core.paths import resource_path
from app.services.config_service import ConfigService
from app.services.supabase_service import SupabaseService
from app.ui.app_shell import AppShell
from app.ui.login_window import LoginWindow


def configure_windows_app_identity() -> None:
    if sys.platform != "win32":
        return

    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "NayibC.MVP.Desktop.2"
        )
    except Exception:
        pass


class MVPApplication:
    def __init__(self) -> None:
        configure_windows_app_identity()

        self.qt_app = QApplication(sys.argv)
        self.qt_app.setApplicationName("MVP")
        self.qt_app.setApplicationDisplayName("MVP")
        self.qt_app.setOrganizationName("Nayib C.")
        self.qt_app.setWindowIcon(
            QIcon(
                str(
                    resource_path(
                        "app/resources/icons/mvp.ico"
                    )
                )
            )
        )

        theme_path = resource_path(
            "app/ui/styles/theme.qss"
        )
        if theme_path.exists():
            self.qt_app.setStyleSheet(
                theme_path.read_text(encoding="utf-8")
            )

        self.config_service = ConfigService()

        # Create the AppData preferences file with safe defaults.
        if not self.config_service.is_ready():
            self.config_service.save(
                openai_key="",
                openai_model="gpt-5-mini",
                github_repository="",
                auto_check_updates=True,
            )

        self.service = SupabaseService(
            self.config_service
        )
        self.login_window = LoginWindow(self.service)
        self.shell: AppShell | None = None

        self.login_window.authenticated.connect(
            self.show_shell
        )

    def show_shell(self) -> None:
        self.login_window.hide()
        self.shell = AppShell(self.service)
        self.shell.logged_out.connect(self.show_login)
        self.shell.show()

    def show_login(self) -> None:
        if self.shell is not None:
            self.shell.close()
            self.shell = None

        self.login_window.clear_password()
        self.login_window.show()

    def run(self) -> int:
        self.login_window.show()
        return self.qt_app.exec()


def main() -> int:
    try:
        return MVPApplication().run()
    except Exception as exc:
        app = QApplication.instance() or QApplication(sys.argv)
        QMessageBox.critical(
            None,
            "MVP no pudo iniciar",
            str(exc),
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
