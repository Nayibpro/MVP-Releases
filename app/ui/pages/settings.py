from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.core.paths import app_data_dir
from app.core.version import APP_VERSION
from app.services.config_service import ConfigService
from app.services.supabase_service import SupabaseService
from app.services.update_service import UpdateService


class PreferencesDialog(QDialog):
    def __init__(
        self,
        config: ConfigService,
        parent=None,
    ) -> None:
        super().__init__(parent)

        self.config = config
        self.setWindowTitle("Preferencias de MVP")
        self.resize(610, 330)

        self.openai_key = QLineEdit(
            config.openai_key()
        )
        self.openai_key.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.openai_key.setPlaceholderText("sk-proj-...")

        self.openai_model = QLineEdit(
            config.openai_model()
        )

        self.repository = QLineEdit(
            config.github_repository()
        )
        self.repository.setPlaceholderText(
            "propietario/repositorio"
        )

        self.auto_updates = QCheckBox(
            "Buscar actualizaciones al iniciar"
        )
        self.auto_updates.setChecked(
            config.auto_check_updates()
        )

        show_key = QCheckBox("Mostrar OpenAI API Key")
        show_key.toggled.connect(
            lambda checked: self.openai_key.setEchoMode(
                QLineEdit.EchoMode.Normal
                if checked
                else QLineEdit.EchoMode.Password
            )
        )

        form = QFormLayout()
        form.addRow("OpenAI API Key", self.openai_key)
        form.addRow("Modelo OpenAI", self.openai_model)
        form.addRow("Repositorio GitHub", self.repository)
        form.addRow("", self.auto_updates)
        form.addRow("", show_key)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.save)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def save(self) -> None:
        try:
            self.config.save(
                openai_key=self.openai_key.text(),
                openai_model=self.openai_model.text(),
                github_repository=self.repository.text(),
                auto_check_updates=self.auto_updates.isChecked(),
            )
        except Exception as exc:
            QMessageBox.critical(
                self,
                "No se pudo guardar",
                str(exc),
            )
            return

        self.accept()


class SettingsPage(QWidget):
    def __init__(
        self,
        config: ConfigService,
        service: SupabaseService,
    ) -> None:
        super().__init__()

        self.config = config
        self.service = service

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 26, 30, 30)
        layout.setSpacing(16)

        title = QLabel("Configuración")
        title.setObjectName("PageTitle")

        self.summary = QLabel()
        self.summary.setObjectName("SettingsPanel")
        self.summary.setWordWrap(True)

        storage = QLabel(
            "<b>Almacenamiento y sincronización</b><br>"
            f"Preferencias locales: {app_data_dir()}<br><br>"
            "Scripts, favoritos, documentación, workspaces y Vault "
            "se sincronizan mediante el backend integrado de Supabase.<br>"
            "La API Key de OpenAI se guarda en Windows Credential Manager."
        )
        storage.setObjectName("SettingsPanel")
        storage.setWordWrap(True)

        preferences_button = QPushButton(
            "OpenAI y actualizaciones"
        )
        preferences_button.clicked.connect(
            self.edit_preferences
        )

        password_button = QPushButton(
            "Cambiar contraseña"
        )
        password_button.clicked.connect(
            self.change_password
        )

        update_button = QPushButton(
            "Buscar actualizaciones"
        )
        update_button.setProperty(
            "variant",
            "secondary",
        )
        update_button.clicked.connect(
            self.check_updates
        )

        row = QHBoxLayout()
        row.addWidget(preferences_button)
        row.addWidget(password_button)
        row.addWidget(update_button)
        row.addStretch()

        layout.addWidget(title)
        layout.addWidget(self.summary)
        layout.addWidget(storage)
        layout.addLayout(row)
        layout.addStretch()

        self.refresh()

    def refresh(self) -> None:
        ai_state = (
            "Configurada"
            if self.config.openai_key()
            else "No configurada"
        )
        repository = (
            self.config.github_repository()
            or "No configurado"
        )

        self.summary.setText(
            f"<b>MVP {APP_VERSION}</b><br>"
            "Backend Supabase: integrado<br>"
            f"OpenAI: {ai_state} · {self.config.openai_model()}<br>"
            f"Actualizaciones: {repository}"
        )

    def edit_preferences(self) -> None:
        dialog = PreferencesDialog(
            self.config,
            self,
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh()
            QMessageBox.information(
                self,
                "Preferencias guardadas",
                "La configuración fue actualizada.",
            )

    def change_password(self) -> None:
        password, accepted = QInputDialog.getText(
            self,
            "Cambiar contraseña",
            "Nueva contraseña:",
            QLineEdit.EchoMode.Password,
        )

        if not accepted:
            return

        confirmation, accepted = QInputDialog.getText(
            self,
            "Confirmar contraseña",
            "Repite la contraseña:",
            QLineEdit.EchoMode.Password,
        )

        if not accepted:
            return

        if password != confirmation:
            QMessageBox.warning(
                self,
                "No coinciden",
                "Las contraseñas no coinciden.",
            )
            return

        try:
            self.service.change_password(password)
            QMessageBox.information(
                self,
                "Contraseña actualizada",
                "La contraseña de tu cuenta fue actualizada.",
            )
        except Exception as exc:
            QMessageBox.critical(
                self,
                "No se pudo cambiar",
                str(exc),
            )

    def check_updates(self) -> None:
        updater = UpdateService(
            self.config.github_repository()
        )

        try:
            result = updater.check()
        except Exception as exc:
            QMessageBox.critical(
                self,
                "Actualizaciones",
                str(exc),
            )
            return

        if not result["available"]:
            QMessageBox.information(
                self,
                "Actualizaciones",
                (
                    f"MVP {result['current_version']} ya es "
                    "la versión más reciente."
                ),
            )
            return

        answer = QMessageBox.question(
            self,
            "Actualización disponible",
            (
                f"Está disponible {result['latest_version']}.\n\n"
                "¿Descargar e instalar ahora?"
            ),
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        asset = result.get("asset")
        if not asset:
            QMessageBox.information(
                self,
                "Sin instalador",
                (
                    "La versión existe, pero no incluye un "
                    "archivo Setup.exe en GitHub Releases."
                ),
            )
            return

        try:
            installer = updater.download_installer(asset)
            updater.launch_installer(installer)
        except Exception as exc:
            QMessageBox.critical(
                self,
                "No se pudo actualizar",
                str(exc),
            )
