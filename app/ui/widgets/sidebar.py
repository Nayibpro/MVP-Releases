from PySide6.QtCore import Signal
from PySide6.QtWidgets import QButtonGroup, QFrame, QPushButton, QVBoxLayout

class Sidebar(QFrame):
    page_requested = Signal(str)
    ITEMS = [
        ("dashboard", "⌂  Dashboard"),
        ("library", "⌘  Biblioteca"),
        ("workspaces", "▣  Workspaces"),
        ("documents", "▤  Documentación"),
        ("vault", "◆  Vault"),
        ("ai", "✦  AI Assistant"),
        ("settings", "⚙  Configuración"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("Sidebar")
        self.setFixedWidth(230)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 22, 14, 18)
        layout.setSpacing(7)
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        for index, (key, label) in enumerate(self.ITEMS):
            button = QPushButton(label)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.clicked.connect(lambda _=False, page=key: self.page_requested.emit(page))
            self.group.addButton(button)
            layout.addWidget(button)
            if index == 0:
                button.setChecked(True)
        layout.addStretch()
