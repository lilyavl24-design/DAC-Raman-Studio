from PySide6.QtWidgets import (
    QMainWindow,
    QTabWidget,
)

from models.project_model import ProjectModel
from ui.views.stack_view import StackView
from ui.views.peak_tracking_view import PeakTrackingView
from ui.views.peak_fit_view import PeakFitView
from ui.views.results_view import ResultsView


class ProjectWorkspace(QMainWindow):

    def __init__(
        self,
        project_name="Untitled Project",
        parent=None
    ):
        super().__init__(parent)

        self.model = ProjectModel(
            name=project_name,
            excitation_nm=523.0
        )

        self.figure_tabs = QTabWidget()

        self.figure_tabs.setDocumentMode(
            True
        )

        self.figure_tabs.setMovable(
            False
        )

        self.setCentralWidget(
            self.figure_tabs
        )

        self.stack_view = StackView(
            self.model
        )

        self.peak_tracking_view = (
            PeakTrackingView(
                self.model
            )
        )

        self.peak_fit_view = PeakFitView(
            self.model
        )

        self.results_view = ResultsView(
            self.model
        )

        self.figure_tabs.addTab(
            self.stack_view,
            "Spectra Stack"
        )

        self.figure_tabs.addTab(
            self.peak_tracking_view,
            "Peak Tracking"
        )

        self.figure_tabs.addTab(
            self.peak_fit_view,
            "Peak Fits"
        )

        self.figure_tabs.addTab(
            self.results_view,
            "Results"
        )
