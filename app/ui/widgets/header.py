from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
)

from app.core.paths import resource_path


class Header(QFrame):
    search_changed = Signal(str)
    logout_requested = Signal()

    def __init__(self, email: str) -> None:
        super().__init__()

        self.setObjectName("Header")
        self.setFixedHeight(92)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 14, 22, 14)
        layout.setSpacing(16)

        logo = QLabel()
        logo.setObjectName("LogoImage")
        logo.setFixedSize(58, 58)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        pixmap = QPixmap(
            str(resource_path("app/resources/icons/mvp.png"))
        )
        if not pixmap.isNull():
            logo.setPixmap(
                pixmap.scaled(
                    52,
                    52,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )

        title = QLabel("MVP")
        title.setObjectName("AppTitle")

        self.search = QLineEdit()
        self.search.setObjectName("GlobalSearch")
        self.search.setPlaceholderText(
            "Buscar en el módulo actual..."
        )
        self.search.textChanged.connect(self.search_changed)

        user_label = QLabel(email)
        user_label.setObjectName("UserEmail")

        logout_button = QPushButton("Cerrar sesión")
        logout_button.setProperty("variant", "secondary")
        logout_button.clicked.connect(self.logout_requested)

        layout.addWidget(logo)
        layout.addWidget(title)
        layout.addSpacing(24)
        layout.addWidget(self.search, 1)
        layout.addWidget(user_label)
        layout.addWidget(logout_button)
