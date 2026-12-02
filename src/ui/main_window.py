from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QInputDialog,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QToolBar,
)

from app.theme import APP_STYLE
from ui.project_workspace import ProjectWorkspace


class DACRamanWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "DAC Raman Studio"
        )

        self.resize(
            1600,
            900
        )

        self.project_counter = 0

        self.tab_widget = QTabWidget()

        self.tab_widget.setTabsClosable(
            True
        )

        self.tab_widget.setMovable(
            True
        )

        self.tab_widget.setDocumentMode(
            True
        )

        self.tab_widget.tabCloseRequested.connect(
            self.close_project_tab
        )

        self.tab_widget.tabBarDoubleClicked.connect(
            self.rename_project_tab
        )

        self.setCentralWidget(
            self.tab_widget
        )

        self.create_project_toolbar()

        self.add_project_tab(
            "Project 1"
        )

        self.setStyleSheet(
            APP_STYLE
        )

    def create_project_toolbar(self):

        toolbar = QToolBar(
            "Projects"
        )

        toolbar.setMovable(
            False
        )

        self.addToolBar(
            Qt.TopToolBarArea,
            toolbar
        )

        new_project_button = QPushButton(
            "+ New Project"
        )

        new_project_button.clicked.connect(
            self.prompt_for_new_project
        )

        toolbar.addWidget(
            new_project_button
        )

        rename_button = QPushButton(
            "Rename Project"
        )

        rename_button.clicked.connect(
            self.rename_current_project
        )

        toolbar.addWidget(
            rename_button
        )

    def prompt_for_new_project(self):

        self.project_counter += 1

        suggested_name = (
            f"Project {self.project_counter + 1}"
        )

        project_name, accepted = (
            QInputDialog.getText(
                self,
                "New Project",
                "Project name:",
                text=suggested_name
            )
        )

        if not accepted:
            return

        project_name = (
            project_name.strip()
        )

        if not project_name:
            project_name = suggested_name

        self.add_project_tab(
            project_name
        )

    def add_project_tab(
        self,
        project_name
    ):

        workspace = ProjectWorkspace()

        tab_index = self.tab_widget.addTab(
            workspace,
            project_name
        )

        self.tab_widget.setCurrentIndex(
            tab_index
        )

    def close_project_tab(
        self,
        tab_index
    ):

        if self.tab_widget.count() == 1:

            QMessageBox.information(
                self,
                "Project Required",
                "DAC Raman Studio must keep "
                "at least one project open."
            )

            return

        project_name = (
            self.tab_widget.tabText(
                tab_index
            )
        )

        response = QMessageBox.question(
            self,
            "Close Project",
            (
                f"Close '{project_name}'?\n\n"
                "Unsaved in-session processing "
                "changes will be lost."
            ),
            QMessageBox.Yes
            | QMessageBox.No,
            QMessageBox.No
        )

        if response != QMessageBox.Yes:
            return

        workspace = self.tab_widget.widget(
            tab_index
        )

        self.tab_widget.removeTab(
            tab_index
        )

        workspace.deleteLater()

    def rename_project_tab(
        self,
        tab_index
    ):

        if tab_index < 0:
            return

        current_name = (
            self.tab_widget.tabText(
                tab_index
            )
        )

        new_name, accepted = (
            QInputDialog.getText(
                self,
                "Rename Project",
                "Project name:",
                text=current_name
            )
        )

        if not accepted:
            return

        new_name = new_name.strip()

        if not new_name:
            return

        self.tab_widget.setTabText(
            tab_index,
            new_name
        )

    def rename_current_project(self):

        self.rename_project_tab(
            self.tab_widget.currentIndex()
        )
