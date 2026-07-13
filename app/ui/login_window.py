from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.core.paths import resource_path
from app.services.supabase_service import SupabaseService


class LoginWindow(QWidget):
    authenticated = Signal()

    def __init__(self, service: SupabaseService) -> None:
        super().__init__()

        self.service = service
        self.setWindowTitle("MVP")
        self.setFixedSize(500, 610)
        self.setWindowIcon(
            QIcon(
                str(
                    resource_path(
                        "app/resources/icons/mvp.ico"
                    )
                )
            )
        )

        card = QWidget()
        card.setObjectName("LoginCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(42, 30, 42, 28)
        card_layout.setSpacing(12)

        logo = QLabel()
        logo.setObjectName("LoginLogo")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setFixedHeight(78)

        pixmap = QPixmap(
            str(resource_path("app/resources/icons/mvp.png"))
        )
        if not pixmap.isNull():
            logo.setPixmap(
                pixmap.scaled(
                    70,
                    70,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )

        title = QLabel("MVP")
        title.setObjectName("LoginTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel(
            "Tu centro de conocimiento técnico sincronizado"
        )
        subtitle.setObjectName("MutedText")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setWordWrap(True)

        email_label = QLabel("Correo")
        email_label.setObjectName("FieldLabel")

        self.email = QLineEdit()
        self.email.setPlaceholderText("correo@ejemplo.com")
        self.email.setMinimumHeight(42)
        self.email.setClearButtonEnabled(True)

        password_label = QLabel("Contraseña")
        password_label.setObjectName("FieldLabel")

        self.password = QLineEdit()
        self.password.setPlaceholderText("Contraseña")
        self.password.setMinimumHeight(42)
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.returnPressed.connect(self.login)

        forgot_button = QPushButton("¿Olvidaste tu contraseña?")
        forgot_button.setObjectName("LinkButton")
        forgot_button.clicked.connect(self.forgot_password)

        register_button = QPushButton("Crear cuenta")
        register_button.setProperty("variant", "secondary")
        register_button.setMinimumHeight(42)
        register_button.clicked.connect(self.register)

        login_button = QPushButton("Iniciar sesión")
        login_button.setMinimumHeight(42)
        login_button.clicked.connect(self.login)

        buttons = QHBoxLayout()
        buttons.setSpacing(14)
        buttons.addWidget(register_button)
        buttons.addWidget(login_button)

        copyright_label = QLabel("© 2026 Nayib C.")
        copyright_label.setObjectName("LoginCopyright")
        copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card_layout.addWidget(logo)
        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(12)
        card_layout.addWidget(email_label)
        card_layout.addWidget(self.email)
        card_layout.addSpacing(4)
        card_layout.addWidget(password_label)
        card_layout.addWidget(self.password)
        card_layout.addWidget(
            forgot_button,
            alignment=Qt.AlignmentFlag.AlignRight,
        )
        card_layout.addSpacing(8)
        card_layout.addLayout(buttons)
        card_layout.addStretch()
        card_layout.addWidget(copyright_label)

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(24, 24, 24, 24)
        root_layout.addWidget(card)

    def _values(self) -> tuple[str, str] | None:
        email = self.email.text().strip()
        password = self.password.text()

        if not email or not password:
            QMessageBox.warning(
                self,
                "Datos incompletos",
                "Escribe correo y contraseña.",
            )
            return None

        if len(password) < 6:
            QMessageBox.warning(
                self,
                "Contraseña inválida",
                "Debe tener al menos 6 caracteres.",
            )
            return None

        return email, password

    def login(self) -> None:
        values = self._values()
        if values is None:
            return

        try:
            response = self.service.sign_in(*values)
            if response.user:
                self.authenticated.emit()
        except Exception as exc:
            QMessageBox.critical(
                self,
                "No fue posible iniciar sesión",
                self._friendly(exc),
            )

    def register(self) -> None:
        values = self._values()
        if values is None:
            return

        try:
            response = self.service.sign_up(*values)
            if response.session:
                self.authenticated.emit()
            else:
                QMessageBox.information(
                    self,
                    "Confirma tu correo",
                    (
                        "La cuenta fue creada. Confirma el correo "
                        "antes de iniciar sesión."
                    ),
                )
        except Exception as exc:
            QMessageBox.critical(
                self,
                "No fue posible crear la cuenta",
                self._friendly(exc),
            )

    def forgot_password(self) -> None:
        default_email = self.email.text().strip()
        email, accepted = QInputDialog.getText(
            self,
            "Recuperar contraseña",
            "Correo de la cuenta:",
            QLineEdit.EchoMode.Normal,
            default_email,
        )

        if not accepted or not email.strip():
            return

        try:
            self.service.send_password_reset(email)
            QMessageBox.information(
                self,
                "Correo enviado",
                (
                    "Supabase envió el enlace de recuperación. "
                    "Revisa tu bandeja de entrada y correo no deseado.\n\n"
                    "La URL de recuperación depende de la configuración "
                    "de Authentication > URL Configuration en Supabase."
                ),
            )
        except Exception as exc:
            QMessageBox.critical(
                self,
                "No se pudo enviar el correo",
                str(exc),
            )

    def clear_password(self) -> None:
        self.password.clear()

    @staticmethod
    def _friendly(exc: Exception) -> str:
        text = str(exc)
        replacements = {
            "Invalid login credentials": (
                "Correo o contraseña incorrectos."
            ),
            "Email not confirmed": "Primero confirma tu correo.",
            "User already registered": (
                "Ya existe una cuenta con ese correo."
            ),
        }

        for source, replacement in replacements.items():
            if source in text:
                return replacement

        return text
