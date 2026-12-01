from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QListWidget,
    QLabel,
)

from plotting.plot_widget import RamanPlotWidget
from app.theme import APP_STYLE


class DACRamanWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("DAC Raman Studio Alpha")
        self.resize(1600, 900)

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)

        # LEFT
        left_panel = QVBoxLayout()

        left_panel.addWidget(QLabel("Spectra"))

        spectra_list = QListWidget()

        spectra_list.addItem("P1")
        spectra_list.addItem("P2")
        spectra_list.addItem("P3")

        left_panel.addWidget(spectra_list)

        left_widget = QWidget()
        left_widget.setLayout(left_panel)

        # CENTER

        plot_widget = RamanPlotWidget()

        # RIGHT

        right_panel = QVBoxLayout()

        right_panel.addWidget(QLabel("Controls"))

        right_panel.addWidget(
            QPushButton("Import Spectra")
        )

        right_panel.addWidget(
            QPushButton("Import Pressure Table")
        )

        right_panel.addWidget(
            QPushButton("Generate Stack Plot")
        )

        right_panel.addStretch()

        right_widget = QWidget()
        right_widget.setLayout(right_panel)

        main_layout.addWidget(left_widget, 1)
        main_layout.addWidget(plot_widget, 4)
        main_layout.addWidget(right_widget, 1)

        self.setStyleSheet(APP_STYLE)
