from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout

class StatCard(QFrame):
    def __init__(self, title: str) -> None:
        super().__init__()
        self.setObjectName("StatCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        self.value = QLabel("0")
        self.value.setObjectName("StatValue")
        label = QLabel(title)
        label.setObjectName("StatTitle")
        layout.addWidget(self.value)
        layout.addWidget(label)

    def set_value(self, value: int) -> None:
        self.value.setText(str(value))
