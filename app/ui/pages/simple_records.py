from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QListWidgetItem, QMessageBox,
    QPlainTextEdit, QPushButton, QSplitter, QVBoxLayout, QWidget
)
from app.services.supabase_service import SupabaseService

class RecordDialog(QDialog):
    def __init__(self, title: str, row=None, workspace_mode=False, parent=None) -> None:
        super().__init__(parent)
        self.row = row or {}
        self.workspace_mode = workspace_mode
        self.setWindowTitle(title)
        self.resize(690, 520)
        self.name = QLineEdit(self.row.get("name" if workspace_mode else "title", ""))
        self.description = QPlainTextEdit(self.row.get("description", ""))
        self.description.setMaximumHeight(90)
        self.tags = QLineEdit(self.row.get("tags", ""))
        self.content = QPlainTextEdit(self.row.get("content", ""))
        self.content.setObjectName("CodeEditor")

        form = QFormLayout()
        form.addRow("Nombre" if workspace_mode else "Título", self.name)
        form.addRow("Descripción", self.description)
        form.addRow("Etiquetas", self.tags)
        form.addRow("Notas" if workspace_mode else "Contenido Markdown", self.content)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def data(self) -> dict:
        key = "name" if self.workspace_mode else "title"
        return {
            key: self.name.text().strip(),
            "description": self.description.toPlainText().strip(),
            "tags": self.tags.text().strip(),
            "content": self.content.toPlainText(),
        }

class SimpleRecordsPage(QWidget):
    def __init__(self, service: SupabaseService, table: str, title: str, workspace_mode=False) -> None:
        super().__init__()
        self.service, self.table, self.page_title = service, table, title
        self.workspace_mode = workspace_mode
        self.rows, self.selected = [], None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 24)

        title_label = QLabel(title)
        title_label.setObjectName("PageTitle")
        new = QPushButton("+ Nuevo")
        new.clicked.connect(self.create_item)
        top = QHBoxLayout()
        top.addWidget(title_label)
        top.addStretch()
        top.addWidget(new)

        self.list = QListWidget()
        self.list.currentItemChanged.connect(self.show_item)
        self.detail_title = QLabel("Selecciona un elemento")
        self.detail_title.setObjectName("SectionTitle")
        self.description = QLabel("")
        self.description.setObjectName("MutedText")
        self.description.setWordWrap(True)
        self.content = QPlainTextEdit()
        self.content.setReadOnly(True)
        self.content.setObjectName("CodeEditor")

        edit = QPushButton("Editar")
        edit.clicked.connect(self.edit_item)
        delete = QPushButton("Eliminar")
        delete.setProperty("variant", "danger")
        delete.clicked.connect(self.delete_item)
        actions = QHBoxLayout()
        actions.addWidget(edit)
        actions.addStretch()
        actions.addWidget(delete)

        detail = QWidget()
        dl = QVBoxLayout(detail)
        dl.addWidget(self.detail_title)
        dl.addWidget(self.description)
        dl.addWidget(self.content, 1)
        dl.addLayout(actions)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self.list)
        splitter.addWidget(detail)
        splitter.setSizes([330, 850])
        layout.addLayout(top)
        layout.addWidget(splitter, 1)
        self.reload()

    def key(self): return "name" if self.workspace_mode else "title"

    def reload(self) -> None:
        try:
            self.rows = self.service.list_rows(self.table)
            self.apply_filter("")
        except Exception as exc:
            QMessageBox.critical(self, "Error", str(exc))

    def apply_filter(self, text: str) -> None:
        query = text.strip().lower()
        self.list.clear()
        for row in self.rows:
            haystack = " ".join(str(row.get(k, "")) for k in (self.key(), "description", "tags", "content")).lower()
            if query and query not in haystack:
                continue
            item = QListWidgetItem(
                f"{row.get(self.key(), 'Sin nombre')}\n{row.get('description') or 'Sin descripción'}"
            )
            item.setData(Qt.ItemDataRole.UserRole, row)
            self.list.addItem(item)
        if self.list.count(): self.list.setCurrentRow(0)

    def show_item(self, current, _previous) -> None:
        if not current: return
        self.selected = current.data(Qt.ItemDataRole.UserRole)
        self.detail_title.setText(self.selected.get(self.key(), "Sin nombre"))
        text = self.selected.get("description") or "Sin descripción"
        if self.selected.get("tags"): text += f"\nEtiquetas: {self.selected['tags']}"
        self.description.setText(text)
        self.content.setPlainText(self.selected.get("content", ""))

    def create_item(self) -> None:
        dialog = RecordDialog(f"Nuevo - {self.page_title}", workspace_mode=self.workspace_mode, parent=self)
        if dialog.exec() != QDialog.DialogCode.Accepted: return
        data = dialog.data()
        if not data[self.key()]:
            QMessageBox.warning(self, "Dato obligatorio", "Escribe un nombre.")
            return
        try:
            self.service.insert_row(self.table, data)
            self.reload()
        except Exception as exc:
            QMessageBox.critical(self, "No se pudo guardar", str(exc))

    def edit_item(self) -> None:
        if not self.selected: return
        dialog = RecordDialog(f"Editar - {self.page_title}", self.selected, self.workspace_mode, self)
        if dialog.exec() != QDialog.DialogCode.Accepted: return
        try:
            self.service.update_row(self.table, self.selected["id"], dialog.data())
            self.reload()
        except Exception as exc:
            QMessageBox.critical(self, "No se pudo actualizar", str(exc))

    def delete_item(self) -> None:
        if not self.selected: return
        if QMessageBox.question(self, "Eliminar", "¿Eliminar este elemento?") != QMessageBox.StandardButton.Yes:
            return
        try:
            self.service.delete_row(self.table, self.selected["id"])
            self.reload()
        except Exception as exc:
            QMessageBox.critical(self, "No se pudo eliminar", str(exc))
