from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from app.services.import_service import ScriptImportService
from app.services.supabase_service import SupabaseService


class ScriptDialog(QDialog):
    def __init__(self, row: dict | None = None, parent=None) -> None:
        super().__init__(parent)

        self.row = row or {}
        self.setWindowTitle("Editar script" if row else "Nuevo script")
        self.resize(760, 620)

        self.title = QLineEdit(self.row.get("title", ""))

        self.description = QPlainTextEdit(
            self.row.get("description", "")
        )
        self.description.setMaximumHeight(90)

        self.category = QLineEdit(
            self.row.get("category", "")
        )

        self.language = QComboBox()
        self.language.addItems(
            [
                "PowerShell",
                "Python",
                "Bash",
                "CMD",
                "SQL",
                "Otro",
            ]
        )
        index = self.language.findText(
            self.row.get("language", "PowerShell")
        )
        self.language.setCurrentIndex(max(index, 0))

        self.tags = QLineEdit(
            self.row.get("tags", "")
        )

        self.favorite = QCheckBox("Favorito")
        self.favorite.setChecked(
            bool(self.row.get("is_favorite", False))
        )

        self.admin = QCheckBox(
            "Requiere administrador"
        )
        self.admin.setChecked(
            bool(self.row.get("requires_admin", False))
        )

        self.code = QPlainTextEdit(
            self.row.get("code", "")
        )
        self.code.setObjectName("CodeEditor")

        form = QFormLayout()
        form.addRow("Nombre", self.title)
        form.addRow("Descripción", self.description)
        form.addRow("Categoría", self.category)
        form.addRow("Lenguaje", self.language)
        form.addRow("Etiquetas", self.tags)
        form.addRow("", self.favorite)
        form.addRow("", self.admin)
        form.addRow("Código", self.code)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def data(self) -> dict:
        return {
            "title": self.title.text().strip(),
            "description": (
                self.description.toPlainText().strip()
            ),
            "category": self.category.text().strip(),
            "language": self.language.currentText(),
            "tags": self.tags.text().strip(),
            "is_favorite": self.favorite.isChecked(),
            "requires_admin": self.admin.isChecked(),
            "code": self.code.toPlainText(),
        }


class LibraryPage(QWidget):
    def __init__(self, service: SupabaseService) -> None:
        super().__init__()

        self.service = service
        self.rows: list[dict] = []
        self.selected: dict | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 24)

        title = QLabel("Biblioteca")
        title.setObjectName("PageTitle")

        import_files = QPushButton("Importar archivos")
        import_files.setProperty("variant", "secondary")
        import_files.clicked.connect(
            self.import_files
        )

        import_folder = QPushButton("Importar carpeta")
        import_folder.setProperty("variant", "secondary")
        import_folder.clicked.connect(
            self.import_folder
        )

        new_button = QPushButton("+ Nuevo script")
        new_button.clicked.connect(self.create_item)

        top = QHBoxLayout()
        top.addWidget(title)
        top.addStretch()
        top.addWidget(import_files)
        top.addWidget(import_folder)
        top.addWidget(new_button)

        self.list = QListWidget()
        self.list.currentItemChanged.connect(
            self.show_item
        )

        self.detail_title = QLabel(
            "Selecciona un script"
        )
        self.detail_title.setObjectName("SectionTitle")

        self.meta = QLabel("")
        self.meta.setObjectName("MutedText")
        self.meta.setWordWrap(True)

        self.code = QPlainTextEdit()
        self.code.setReadOnly(True)
        self.code.setObjectName("CodeEditor")

        copy_button = QPushButton("Copiar")
        copy_button.clicked.connect(self.copy_code)

        edit_button = QPushButton("Editar")
        edit_button.clicked.connect(self.edit_item)

        delete_button = QPushButton("Eliminar")
        delete_button.setProperty("variant", "danger")
        delete_button.clicked.connect(self.delete_item)

        actions = QHBoxLayout()
        actions.addWidget(copy_button)
        actions.addWidget(edit_button)
        actions.addStretch()
        actions.addWidget(delete_button)

        detail = QWidget()
        detail_layout = QVBoxLayout(detail)
        detail_layout.addWidget(self.detail_title)
        detail_layout.addWidget(self.meta)
        detail_layout.addWidget(self.code, 1)
        detail_layout.addLayout(actions)

        splitter = QSplitter(
            Qt.Orientation.Horizontal
        )
        splitter.addWidget(self.list)
        splitter.addWidget(detail)
        splitter.setSizes([330, 850])

        layout.addLayout(top)
        layout.addWidget(splitter, 1)

        self.reload()

    def reload(self) -> None:
        try:
            self.rows = self.service.list_rows("scripts")
            self.apply_filter("")
        except Exception as exc:
            QMessageBox.critical(
                self,
                "Error de biblioteca",
                str(exc),
            )

    def apply_filter(self, text: str) -> None:
        query = text.strip().lower()
        self.list.clear()

        for row in self.rows:
            haystack = " ".join(
                str(row.get(key, ""))
                for key in (
                    "title",
                    "description",
                    "category",
                    "language",
                    "tags",
                    "code",
                )
            ).lower()

            if query and query not in haystack:
                continue

            star = (
                "★ "
                if row.get("is_favorite")
                else ""
            )

            item = QListWidgetItem(
                f"{star}{row.get('title', 'Sin nombre')}\n"
                f"{row.get('category') or 'Sin categoría'} · "
                f"{row.get('language') or 'Sin lenguaje'}"
            )
            item.setData(
                Qt.ItemDataRole.UserRole,
                row,
            )
            self.list.addItem(item)

        if self.list.count():
            self.list.setCurrentRow(0)
        else:
            self.selected = None
            self.detail_title.setText("Sin resultados")
            self.meta.clear()
            self.code.clear()

    def show_item(self, current, _previous) -> None:
        if not current:
            return

        self.selected = current.data(
            Qt.ItemDataRole.UserRole
        )
        row = self.selected

        self.detail_title.setText(
            row.get("title", "Sin nombre")
        )

        flags = []
        if row.get("is_favorite"):
            flags.append("Favorito")
        if row.get("requires_admin"):
            flags.append(
                "Requiere administrador"
            )

        text = (
            f"{row.get('category') or 'Sin categoría'} · "
            f"{row.get('language') or 'Sin lenguaje'}"
        )

        if flags:
            text += " · " + " · ".join(flags)

        text += (
            "\n"
            + (
                row.get("description")
                or "Sin descripción"
            )
        )

        if row.get("tags"):
            text += f"\nEtiquetas: {row['tags']}"

        self.meta.setText(text)
        self.code.setPlainText(
            row.get("code", "")
        )

    def create_item(self) -> None:
        dialog = ScriptDialog(parent=self)

        if (
            dialog.exec()
            != QDialog.DialogCode.Accepted
        ):
            return

        data = dialog.data()

        if not data["title"] or not data["code"]:
            QMessageBox.warning(
                self,
                "Datos incompletos",
                "Nombre y código son obligatorios.",
            )
            return

        try:
            self.service.insert_row(
                "scripts",
                data,
            )
            self.reload()
        except Exception as exc:
            QMessageBox.critical(
                self,
                "No se pudo guardar",
                str(exc),
            )

    def import_files(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Seleccionar scripts",
            "",
            (
                "Scripts (*.ps1 *.py *.sh *.bat *.cmd *.sql);;"
                "Todos los archivos (*.*)"
            ),
        )

        if paths:
            self._import_paths(paths)

    def import_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self,
            "Seleccionar carpeta de scripts",
        )

        if folder:
            self._import_paths([folder])

    def _import_paths(self, paths: list[str]) -> None:
        files = ScriptImportService.supported_files(
            paths
        )

        if not files:
            QMessageBox.information(
                self,
                "Sin archivos compatibles",
                (
                    "No se encontraron archivos .ps1, .py, "
                    ".sh, .bat, .cmd o .sql."
                ),
            )
            return

        imported = 0
        failed: list[str] = []

        for path in files:
            try:
                self.service.insert_row(
                    "scripts",
                    ScriptImportService.to_record(
                        path
                    ),
                )
                imported += 1
            except Exception as exc:
                failed.append(
                    f"{path.name}: {exc}"
                )

        self.reload()

        message = (
            f"Scripts importados: {imported}"
        )

        if failed:
            message += (
                "\n\nNo se pudieron importar:\n"
                + "\n".join(failed[:10])
            )

        QMessageBox.information(
            self,
            "Importación terminada",
            message,
        )

    def edit_item(self) -> None:
        if not self.selected:
            return

        dialog = ScriptDialog(
            self.selected,
            self,
        )

        if (
            dialog.exec()
            != QDialog.DialogCode.Accepted
        ):
            return

        try:
            self.service.update_row(
                "scripts",
                self.selected["id"],
                dialog.data(),
            )
            self.reload()
        except Exception as exc:
            QMessageBox.critical(
                self,
                "No se pudo actualizar",
                str(exc),
            )

    def delete_item(self) -> None:
        if not self.selected:
            return

        answer = QMessageBox.question(
            self,
            "Eliminar",
            "¿Eliminar este script?",
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.service.delete_row(
                "scripts",
                self.selected["id"],
            )
            self.reload()
        except Exception as exc:
            QMessageBox.critical(
                self,
                "No se pudo eliminar",
                str(exc),
            )

    def copy_code(self) -> None:
        if self.selected:
            QGuiApplication.clipboard().setText(
                self.selected.get("code", "")
            )
