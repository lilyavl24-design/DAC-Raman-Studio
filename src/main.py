from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QListWidget,
    QSlider,
)
from PySide6.QtCore import Qt
import sys


class DACRamanStudio(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("DAC Raman Studio")
        self.resize(1400, 900)

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)

        # Left Panel
        left_panel = QVBoxLayout()

        left_panel.addWidget(QLabel("Spectra"))

        self.spectra_list = QListWidget()
        left_panel.addWidget(self.spectra_list)

        # Center Panel
        center_panel = QVBoxLayout()

        self.plot_placeholder = QLabel(
            "Plot Area\n\nFuture Raman Spectra Display"
        )

        self.plot_placeholder.setAlignment(Qt.AlignCenter)

        center_panel.addWidget(self.plot_placeholder)

        # Right Panel
        right_panel = QVBoxLayout()

        right_panel.addWidget(QLabel("Controls"))

        right_panel.addWidget(QLabel("Offset"))

        offset_slider = QSlider(Qt.Horizontal)
        right_panel.addWidget(offset_slider)

        right_panel.addWidget(QLabel("Line Width"))

        linewidth_slider = QSlider(Qt.Horizontal)
        right_panel.addWidget(linewidth_slider)

        import_button = QPushButton("Import Spectra")
        right_panel.addWidget(import_button)

        pressure_button = QPushButton("Import Pressure Table")
        right_panel.addWidget(pressure_button)

        plot_button = QPushButton("Generate Stack Plot")
        right_panel.addWidget(plot_button)

        right_panel.addStretch()

        left_widget = QWidget()
        left_widget.setLayout(left_panel)

        center_widget = QWidget()
        center_widget.setLayout(center_panel)

        right_widget = QWidget()
        right_widget.setLayout(right_panel)

        main_layout.addWidget(left_widget, 1)
        main_layout.addWidget(center_widget, 4)
        main_layout.addWidget(right_widget, 1)

        self.apply_theme()

    def apply_theme(self):
        self.setStyleSheet(
            """
            QMainWindow, QWidget {
                background-color: #111827;
                color: white;
            }

            QLabel {
                color: #B58AD8;
                font-size: 12pt;
            }

            QPushButton {
                background-color: #8BC5FF;
                color: black;
                border-radius: 5px;
                padding: 6px;
            }

            QListWidget {
                background-color: #1E293B;
            }
            """
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = DACRamanStudio()
    window.show()

    sys.exit(app.exec())
