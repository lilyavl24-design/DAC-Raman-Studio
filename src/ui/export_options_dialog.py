from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QLabel,
    QVBoxLayout,
)


class ExportOptionsDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Publication Figure Options")

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Spectrum labels"))

        self.pressure_checkbox = QCheckBox("Show pressure labels (GPa)")
        self.pressure_checkbox.setChecked(True)
        layout.addWidget(self.pressure_checkbox)

        self.point_checkbox = QCheckBox("Show pressure-point labels (P1, P2, ...)")
        self.point_checkbox.setChecked(False)
        layout.addWidget(self.point_checkbox)

        self.filename_checkbox = QCheckBox("Show spectrum filenames")
        self.filename_checkbox.setChecked(False)
        layout.addWidget(self.filename_checkbox)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def options(self):
        return {
            "show_pressure": self.pressure_checkbox.isChecked(),
            "show_point": self.point_checkbox.isChecked(),
            "show_filename": self.filename_checkbox.isChecked(),
        }
