from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QListWidget,
)

from plotting.plot_widget import RamanPlotWidget
from app.theme import APP_STYLE


class DACRamanWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("DAC Raman Studio Alpha 0.3")
        self.resize(1600, 900)

        central = QWidget()
        self.setCentralWidget(central)

        layout = QHBoxLayout(central)

        self.spectra_list = QListWidget()

        self.plot_widget = RamanPlotWidget()

        controls = QVBoxLayout()

        controls.addWidget(QLabel("Controls"))

        controls.addWidget(QPushButton("Import Spectra"))

        controls.addWidget(QPushButton("Import Pressure Table"))

        controls.addWidget(QPushButton("Generate Stack Plot"))

        controls.addStretch()

        controls_widget = QWidget()
        controls_widget.setLayout(controls)

        layout.addWidget(self.spectra_list, 1)
        layout.addWidget(self.plot_widget, 4)
        layout.addWidget(controls_widget, 1)

        self.setStyleSheet(APP_STYLE)
