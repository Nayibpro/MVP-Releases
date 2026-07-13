from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.services.ai_service import AIService
from app.services.supabase_service import SupabaseService


class AIAssistantPage(QWidget):
    def __init__(self, service: SupabaseService) -> None:
        super().__init__()

        self.service = service
        self.ai = AIService(service.config_service)
        self.rows: list[dict] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 24)
        layout.setSpacing(14)

        title = QLabel("AI Assistant")
        title.setObjectName("PageTitle")

        info = QLabel(
            "Selecciona un script guardado o pega contenido. "
            "La API Key se administra desde Configuración."
        )
        info.setObjectName("InfoPanel")
        info.setWordWrap(True)

        self.combo = QComboBox()
        self.combo.currentIndexChanged.connect(self.load_script)

        refresh = QPushButton("Actualizar scripts")
        refresh.setProperty("variant", "secondary")
        refresh.clicked.connect(self.refresh_scripts)

        selector = QHBoxLayout()
        selector.addWidget(self.combo, 1)
        selector.addWidget(refresh)

        self.input = QPlainTextEdit()
        self.input.setObjectName("CodeEditor")
        self.input.setPlaceholderText(
            "Pega aquí un script o procedimiento..."
        )

        self.action = QComboBox()
        self.action.addItems(AIService.ACTIONS.keys())

        run = QPushButton("Ejecutar análisis")
        run.clicked.connect(self.run_ai)

        actions = QHBoxLayout()
        actions.addWidget(self.action)
        actions.addWidget(run)
        actions.addStretch()

        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setPlaceholderText(
            "La respuesta aparecerá aquí."
        )

        layout.addWidget(title)
        layout.addWidget(info)
        layout.addLayout(selector)
        layout.addWidget(QLabel("Entrada"))
        layout.addWidget(self.input, 1)
        layout.addLayout(actions)
        layout.addWidget(QLabel("Resultado"))
        layout.addWidget(self.output, 1)

        self.refresh_scripts()

    def refresh_scripts(self) -> None:
        try:
            self.rows = self.service.list_rows("scripts")
            self.combo.clear()
            self.combo.addItem("Seleccionar script...", None)

            for row in self.rows:
                self.combo.addItem(
                    row.get("title", "Sin nombre"),
                    row,
                )
        except Exception as exc:
            QMessageBox.warning(
                self,
                "No se cargaron scripts",
                str(exc),
            )

    def load_script(self) -> None:
        row = self.combo.currentData()
        if row:
            self.input.setPlainText(row.get("code", ""))

    def run_ai(self) -> None:
        try:
            self.output.setPlainText("Procesando...")
            result = self.ai.run(
                self.action.currentText(),
                self.input.toPlainText(),
            )
            self.output.setPlainText(result)
        except Exception as exc:
            self.output.clear()
            QMessageBox.critical(
                self,
                "AI Assistant",
                str(exc),
            )
