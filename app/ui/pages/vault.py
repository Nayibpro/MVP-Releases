from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout,
    QInputDialog, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QMessageBox, QPlainTextEdit, QPushButton, QSplitter, QVBoxLayout, QWidget
)
from app.services.crypto_service import CryptoService
from app.services.supabase_service import SupabaseService

class VaultDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Nuevo elemento cifrado")
        self.resize(600, 450)
        self.title = QLineEdit()
        self.kind = QComboBox()
        self.kind.addItems(["API Key", "Token", "Client Secret", "Licencia", "Certificado", "Otro"])
        self.username = QLineEdit()
        self.secret = QPlainTextEdit()
        self.notes = QPlainTextEdit()
        self.notes.setMaximumHeight(90)
        self.master = QLineEdit()
        self.master.setEchoMode(QLineEdit.EchoMode.Password)
        self.master.setPlaceholderText("No se guarda; se usa para cifrar localmente")
        form = QFormLayout()
        form.addRow("Nombre", self.title)
        form.addRow("Tipo", self.kind)
        form.addRow("Usuario/Referencia", self.username)
        form.addRow("Secreto", self.secret)
        form.addRow("Notas", self.notes)
        form.addRow("Contraseña maestra", self.master)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

class VaultPage(QWidget):
    def __init__(self, service: SupabaseService) -> None:
        super().__init__()
        self.service = service
        self.rows, self.selected = [], None
        self.decrypted = ""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 24)

        title = QLabel("Vault")
        title.setObjectName("PageTitle")
        info = QLabel(
            "Los secretos se cifran localmente con AES-GCM antes de enviarse a Supabase. "
            "La contraseña maestra no se almacena."
        )
        info.setObjectName("InfoPanel")
        info.setWordWrap(True)
        new = QPushButton("+ Nuevo elemento")
        new.clicked.connect(self.create_item)
        top = QHBoxLayout()
        top.addWidget(title)
        top.addStretch()
        top.addWidget(new)

        self.list = QListWidget()
        self.list.currentItemChanged.connect(self.show_item)
        self.detail_title = QLabel("Selecciona un elemento")
        self.detail_title.setObjectName("SectionTitle")
        self.meta = QLabel("")
        self.meta.setObjectName("MutedText")
        self.meta.setWordWrap(True)
        self.secret_view = QPlainTextEdit()
        self.secret_view.setReadOnly(True)
        self.secret_view.setPlaceholderText("Pulsa Desbloquear para descifrar el contenido.")

        unlock = QPushButton("Desbloquear")
        unlock.clicked.connect(self.unlock)
        copy = QPushButton("Copiar secreto")
        copy.clicked.connect(self.copy_secret)
        delete = QPushButton("Eliminar")
        delete.setProperty("variant", "danger")
        delete.clicked.connect(self.delete_item)
        actions = QHBoxLayout()
        actions.addWidget(unlock)
        actions.addWidget(copy)
        actions.addStretch()
        actions.addWidget(delete)

        detail = QWidget()
        dl = QVBoxLayout(detail)
        dl.addWidget(self.detail_title)
        dl.addWidget(self.meta)
        dl.addWidget(self.secret_view, 1)
        dl.addLayout(actions)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self.list)
        splitter.addWidget(detail)
        splitter.setSizes([330, 850])
        layout.addLayout(top)
        layout.addWidget(info)
        layout.addWidget(splitter, 1)
        self.reload()

    def reload(self) -> None:
        try:
            self.rows = self.service.list_rows("vault_items")
            self.apply_filter("")
        except Exception as exc:
            QMessageBox.critical(self, "Error de Vault", str(exc))

    def apply_filter(self, text: str) -> None:
        query = text.strip().lower()
        self.list.clear()
        for row in self.rows:
            haystack = " ".join(str(row.get(k, "")) for k in ("title", "item_type", "username", "notes")).lower()
            if query and query not in haystack:
                continue
            item = QListWidgetItem(f"{row.get('title', 'Sin nombre')}\n{row.get('item_type', 'Otro')}")
            item.setData(Qt.ItemDataRole.UserRole, row)
            self.list.addItem(item)
        if self.list.count(): self.list.setCurrentRow(0)

    def show_item(self, current, _previous) -> None:
        self.decrypted = ""
        self.secret_view.clear()
        if not current: return
        self.selected = current.data(Qt.ItemDataRole.UserRole)
        self.detail_title.setText(self.selected.get("title", "Sin nombre"))
        self.meta.setText(
            f"Tipo: {self.selected.get('item_type', 'Otro')}\n"
            f"Referencia: {self.selected.get('username') or 'N/A'}\n"
            f"Notas: {self.selected.get('notes') or 'Sin notas'}"
        )

    def create_item(self) -> None:
        dialog = VaultDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted: return
        try:
            encrypted = CryptoService.encrypt(dialog.secret.toPlainText(), dialog.master.text())
            self.service.insert_row("vault_items", {
                "title": dialog.title.text().strip(),
                "item_type": dialog.kind.currentText(),
                "username": dialog.username.text().strip(),
                "notes": dialog.notes.toPlainText().strip(),
                **encrypted,
            })
            self.reload()
        except Exception as exc:
            QMessageBox.critical(self, "No se pudo cifrar/guardar", str(exc))

    def unlock(self) -> None:
        if not self.selected: return
        password, ok = QInputDialog.getText(
            self, "Desbloquear", "Contraseña maestra:", QLineEdit.EchoMode.Password
        )
        if not ok: return
        try:
            self.decrypted = CryptoService.decrypt(
                self.selected["ciphertext"], self.selected["salt"],
                self.selected["nonce"], password
            )
            self.secret_view.setPlainText(self.decrypted)
        except Exception:
            QMessageBox.critical(
                self, "No fue posible descifrar",
                "La contraseña es incorrecta o el contenido está dañado."
            )

    def copy_secret(self) -> None:
        if not self.decrypted:
            QMessageBox.information(self, "Vault bloqueado", "Primero desbloquea el elemento.")
            return
        QGuiApplication.clipboard().setText(self.decrypted)

    def delete_item(self) -> None:
        if not self.selected: return
        if QMessageBox.question(self, "Eliminar", "¿Eliminar este secreto cifrado?") != QMessageBox.StandardButton.Yes:
            return
        try:
            self.service.delete_row("vault_items", self.selected["id"])
            self.reload()
        except Exception as exc:
            QMessageBox.critical(self, "No se pudo eliminar", str(exc))
