from PySide6.QtWidgets import QGridLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget
from app.services.supabase_service import SupabaseService
from app.ui.widgets.stat_card import StatCard

class DashboardPage(QWidget):
    def __init__(self, service: SupabaseService) -> None:
        super().__init__()
        self.service = service
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 26, 30, 30)
        layout.setSpacing(18)

        title = QLabel("Dashboard")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Resumen de tu conocimiento técnico sincronizado.")
        subtitle.setObjectName("MutedText")
        refresh = QPushButton("Actualizar estadísticas")
        refresh.setProperty("variant", "secondary")
        refresh.clicked.connect(self.refresh)

        header = QGridLayout()
        header.addWidget(title, 0, 0)
        header.addWidget(subtitle, 1, 0)
        header.addWidget(refresh, 0, 1, 2, 1)

        self.cards = {
            "scripts": StatCard("Scripts"),
            "documents": StatCard("Documentos"),
            "workspaces": StatCard("Workspaces"),
            "vault": StatCard("Elementos cifrados"),
        }
        cards = QGridLayout()
        cards.setSpacing(14)
        for i, card in enumerate(self.cards.values()):
            cards.addWidget(card, i // 2, i % 2)

        info = QLabel("Consejo: usa la búsqueda superior para filtrar el módulo abierto.")
        info.setObjectName("InfoPanel")

        layout.addLayout(header)
        layout.addLayout(cards)
        layout.addWidget(info)
        layout.addStretch()
        self.refresh()

    def refresh(self) -> None:
        try:
            counts = self.service.dashboard_counts()
            for key, card in self.cards.items():
                card.set_value(counts.get(key, 0))
        except Exception as exc:
            QMessageBox.warning(self, "No fue posible actualizar", str(exc))
