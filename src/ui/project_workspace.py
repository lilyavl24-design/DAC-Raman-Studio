from pathlib import Path 
import re
import pyqtgraph.exporters
import numpy as np
import matplotlib.pyplot as plt

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QLabel,
    QFileDialog,
    QMessageBox,
    QTextEdit,
    QSlider,
    QCheckBox,
    QDoubleSpinBox,
    QScrollArea,
)

from PySide6.QtCore import Qt

from plotting.plot_widget import RamanPlotWidget
from app.theme import APP_STYLE
from importers.spe_probe import inspect_spe_file
from importers.spe_reader import read_spe
from processing.cosmic_rays import (
    detect_cosmic_rays,
    replace_cosmic_ray,
)

from app.experiment_rules import (
    get_dac_number,
    get_pressure_point,
    get_pressure_gpa,
    select_best_files,
)
from ui.collapsible_section import CollapsibleSection

class ProjectWorkspace(QMainWindow):

    def __init__(self):
        super().__init__()

        # =====================================================
        # PROJECT STATE
        # =====================================================

        self.spe_files = []
        self.loaded_spectra = {}

        self.stack_mode = False

        self.cosmic_candidates = []
        self.cosmic_candidate_position = 0

        self.processed_intensity = {}
        self.cosmic_removed_indices = {}

        # =====================================================
        # CENTRAL PROJECT WIDGET
        # =====================================================

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        main_layout.setContentsMargins(
            8,
            8,
            8,
            8
        )

        main_layout.setSpacing(8)

        # =====================================================
        # LEFT PANEL: SPECTRUM LIST
        # =====================================================

        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)

        left_layout.setContentsMargins(
            4,
            4,
            4,
            4
        )

        left_layout.addWidget(
            QLabel("Spectra")
        )

        self.spectra_list = QListWidget()

        self.spectra_list.itemSelectionChanged.connect(
            self.handle_spectrum_selection
        )

        self.spectra_list.itemChanged.connect(
            self.handle_checkbox_change
        )

        left_layout.addWidget(
            self.spectra_list
        )

        self.select_all_button = QPushButton(
            "Select All"
        )

        self.select_all_button.clicked.connect(
            self.select_all_spectra
        )

        left_layout.addWidget(
            self.select_all_button
        )

        self.clear_button = QPushButton(
            "Clear Spectra"
        )

        self.clear_button.clicked.connect(
            self.clear_spectra
        )

        left_layout.addWidget(
            self.clear_button
        )

        # =====================================================
        # CENTER PANEL: RAMAN PLOT
        # =====================================================

        self.plot_widget = RamanPlotWidget()

        # =====================================================
        # RIGHT PANEL
        # =====================================================

        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)

        right_layout.setContentsMargins(
            0,
            0,
            0,
            0
        )

        right_layout.setSpacing(8)

        # -----------------------------------------------------
        # Scrollable control area
        # -----------------------------------------------------

        controls_scroll = QScrollArea()

        controls_scroll.setWidgetResizable(
            True
        )

        controls_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        controls_container = QWidget()

        controls_layout = QVBoxLayout(
            controls_container
        )

        controls_layout.setContentsMargins(
            4,
            4,
            4,
            4
        )

        controls_layout.setSpacing(
            8
        )

        controls_scroll.setWidget(
            controls_container
        )

        right_layout.addWidget(
            controls_scroll,
            3
        )

        # =====================================================
        # COLLAPSIBLE SECTIONS
        # =====================================================

        self.data_section = CollapsibleSection(
            "Data & Project",
            expanded=True
        )

        self.stack_section = CollapsibleSection(
            "Stack Plot",
            expanded=True
        )

        self.x_axis_section = CollapsibleSection(
            "X-Axis",
            expanded=False
        )

        self.cosmic_section = CollapsibleSection(
            "Cosmic Ray Review",
            expanded=False
        )

        self.export_section = CollapsibleSection(
            "Export",
            expanded=False
        )

        controls_layout.addWidget(
            self.data_section
        )

        controls_layout.addWidget(
            self.stack_section
        )

        controls_layout.addWidget(
            self.x_axis_section
        )

        controls_layout.addWidget(
            self.cosmic_section
        )

        controls_layout.addWidget(
            self.export_section
        )

        controls_layout.addStretch()

        # =====================================================
        # DATA & PROJECT SECTION
        # =====================================================

        self.import_button = QPushButton(
            "Import SPE Spectra"
        )

        self.import_button.clicked.connect(
            self.import_spectra
        )

        self.data_section.add_widget(
            self.import_button
        )

        self.pressure_button = QPushButton(
            "Import Pressure Table"
        )

        self.data_section.add_widget(
            self.pressure_button
        )

        # =====================================================
        # STACK PLOT SECTION
        # =====================================================

        self.stack_button = QPushButton(
            "Generate Stack Plot"
        )

        self.stack_button.clicked.connect(
            self.generate_stack_plot
        )

        self.stack_section.add_widget(
            self.stack_button
        )

        self.single_view_button = QPushButton(
            "Return to Single Spectrum"
        )

        self.single_view_button.clicked.connect(
            self.return_to_single_view
        )

        self.stack_section.add_widget(
            self.single_view_button
        )

        self.normalize_checkbox = QCheckBox(
            "Normalize Each Spectrum"
        )

        self.normalize_checkbox.setChecked(
            True
        )

        self.normalize_checkbox.stateChanged.connect(
            self.refresh_stack_plot
        )

        self.stack_section.add_widget(
            self.normalize_checkbox
        )

        self.stack_section.add_widget(
            QLabel("Spectrum Offset")
        )

        self.offset_slider = QSlider(
            Qt.Horizontal
        )

        self.offset_slider.setMinimum(
            1
        )

        self.offset_slider.setMaximum(
            120
        )

        self.offset_slider.setValue(
            40
        )

        self.offset_slider.valueChanged.connect(
            self.update_offset_label
        )

        self.stack_section.add_widget(
            self.offset_slider
        )

        self.offset_label = QLabel(
            "Offset: 1.00"
        )

        self.stack_section.add_widget(
            self.offset_label
        )

        # =====================================================
        # X-AXIS SECTION
        # =====================================================

        self.x_axis_section.add_widget(
            QLabel("X-Axis Display Range")
        )

        self.x_min_box = QDoubleSpinBox()

        self.x_min_box.setRange(
            -100000,
            100000
        )

        self.x_min_box.setDecimals(
            1
        )

        self.x_min_box.setValue(
            200
        )

        self.x_min_box.setPrefix(
            "Min: "
        )

        self.x_axis_section.add_widget(
            self.x_min_box
        )

        self.x_max_box = QDoubleSpinBox()

        self.x_max_box.setRange(
            -100000,
            100000
        )

        self.x_max_box.setDecimals(
            1
        )

        self.x_max_box.setValue(
            1000
        )

        self.x_max_box.setPrefix(
            "Max: "
        )

        self.x_axis_section.add_widget(
            self.x_max_box
        )

        self.apply_x_button = QPushButton(
            "Apply X Range"
        )

        self.apply_x_button.clicked.connect(
            self.apply_x_range
        )

        self.x_axis_section.add_widget(
            self.apply_x_button
        )

        self.reset_x_button = QPushButton(
            "Reset X Range"
        )

        self.reset_x_button.clicked.connect(
            self.reset_x_range
        )

        self.x_axis_section.add_widget(
            self.reset_x_button
        )

        # =====================================================
        # COSMIC-RAY REVIEW SECTION
        # =====================================================

        self.cosmic_section.add_widget(
            QLabel("Sensitivity")
        )

        self.cosmic_threshold_slider = QSlider(
            Qt.Horizontal
        )

        self.cosmic_threshold_slider.setMinimum(
            40
        )

        self.cosmic_threshold_slider.setMaximum(
            150
        )

        self.cosmic_threshold_slider.setValue(
            80
        )

        self.cosmic_threshold_slider.valueChanged.connect(
            self.update_cosmic_threshold
        )

        self.cosmic_section.add_widget(
            self.cosmic_threshold_slider
        )

        self.cosmic_threshold_label = QLabel(
            "Sensitivity threshold: 8.0"
        )

        self.cosmic_section.add_widget(
            self.cosmic_threshold_label
        )

        self.find_cosmic_button = QPushButton(
            "Find Cosmic Rays"
        )

        self.find_cosmic_button.clicked.connect(
            self.find_cosmic_rays
        )

        self.cosmic_section.add_widget(
            self.find_cosmic_button
        )

        self.cosmic_status_label = QLabel(
            "Candidates: not scanned"
        )

        self.cosmic_section.add_widget(
            self.cosmic_status_label
        )

        self.previous_cosmic_button = QPushButton(
            "Previous Candidate"
        )

        self.previous_cosmic_button.clicked.connect(
            self.previous_cosmic_candidate
        )

        self.cosmic_section.add_widget(
            self.previous_cosmic_button
        )

        self.next_cosmic_button = QPushButton(
            "Next Candidate"
        )

        self.next_cosmic_button.clicked.connect(
            self.next_cosmic_candidate
        )

        self.cosmic_section.add_widget(
            self.next_cosmic_button
        )

        self.cosmic_position_label = QLabel(
            "Candidate: none"
        )

        self.cosmic_section.add_widget(
            self.cosmic_position_label
        )

        self.keep_cosmic_button = QPushButton(
            "Keep Candidate"
        )

        self.keep_cosmic_button.clicked.connect(
            self.keep_cosmic_candidate
        )

        self.cosmic_section.add_widget(
            self.keep_cosmic_button
        )

        self.remove_cosmic_button = QPushButton(
            "Remove Candidate"
        )

        self.remove_cosmic_button.clicked.connect(
            self.remove_cosmic_candidate
        )

        self.cosmic_section.add_widget(
            self.remove_cosmic_button
        )

        self.undo_cosmic_button = QPushButton(
            "Undo Cosmic Removals"
        )

        self.undo_cosmic_button.clicked.connect(
            self.undo_cosmic_removals
        )

        self.cosmic_section.add_widget(
            self.undo_cosmic_button
        )

        # =====================================================
        # EXPORT SECTION
        # =====================================================

        self.export_button = QPushButton(
            "Export Publication Figure"
        )

        self.export_button.clicked.connect(
            self.export_figure
        )

        self.export_section.add_widget(
            self.export_button
        )

        # =====================================================
        # METADATA PANEL
        # =====================================================

        metadata_label = QLabel(
            "Selected SPE Metadata"
        )

        right_layout.addWidget(
            metadata_label
        )

        self.metadata_box = QTextEdit()

        self.metadata_box.setReadOnly(
            True
        )

        self.metadata_box.setPlaceholderText(
            "Select a spectrum to view metadata."
        )

        self.metadata_box.setMaximumHeight(
            175
        )

        right_layout.addWidget(
            self.metadata_box
        )

        # =====================================================
        # ASSEMBLE THREE-PANEL PROJECT LAYOUT
        # =====================================================

        main_layout.addWidget(
            left_widget,
            1
        )

        main_layout.addWidget(
            self.plot_widget,
            4
        )

        main_layout.addWidget(
            right_widget,
            1
        )

        self.setStyleSheet(
            APP_STYLE
        )

    def extract_pressure_point(self, filename):

        match = re.search(
            r"(?:^|_)P(\d+)(?:_|\.|$)",
            filename,
            flags=re.IGNORECASE,
        )

        if match:
            return int(match.group(1))

        return 999999

    def import_spectra(self):

        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select SPE Spectra",
            "",
            "SPE Files (*.spe)",
        )

        if not files:
            return
            
        files = select_best_files(files)

        files = sorted(
            files,
            key=lambda filepath: (
                get_pressure_gpa(filepath)
                if get_pressure_gpa(filepath) is not None
                else 999999,
                Path(filepath).name.lower(),
            ),
        )

        for filepath in files:

            try:
                info = inspect_spe_file(filepath)

                self.spe_files.append(info)

                pressure = get_pressure_gpa(info.filename)

                pressure_point = get_pressure_point(info.filename)

                if pressure is not None:
                    display_name = (
                        f"{pressure:.2f} GPa  |  "
                        f"{pressure_point}"
                    )
                else:
                    display_name = info.filename

                item = QListWidgetItem(display_name)
                item.setCheckState(Qt.Checked)
                item.setData(Qt.UserRole, filepath)
                item.setData(
                    Qt.UserRole + 1,
                    info.filename,
                )

                self.spectra_list.addItem(item)

            except Exception as error:

                QMessageBox.warning(
                    self,
                    "Import Error",
                    f"{Path(filepath).name}\n\n{error}",
                )

        if self.spectra_list.count():
            self.spectra_list.setCurrentRow(0)

    def get_loaded_spectrum(self, filepath):

        if filepath not in self.loaded_spectra:

            self.loaded_spectra[filepath] = read_spe(
                filepath,
                row_method="sum",
            )

        return self.loaded_spectra[filepath]

    def handle_spectrum_selection(self):

        self.show_selected_metadata()

        if self.stack_mode:
            return

        item = self.spectra_list.currentItem()

        if item is None:
            return

        filepath = item.data(Qt.UserRole)

        try:
            spectrum = self.get_loaded_spectrum(filepath)
            self.plot_widget.plot_spectrum(spectrum)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Spectrum Error",
                str(error),
            )

    def get_display_intensity(self, filepath):

        if filepath in self.processed_intensity:
            return self.processed_intensity[filepath].copy()

        spectrum = self.get_loaded_spectrum(
            filepath
        )

        return spectrum.intensity.copy()

    def get_checked_spectra(self):

        items = []

        for row in range(self.spectra_list.count()):

            item = self.spectra_list.item(row)

            if item.checkState() == Qt.Checked:
                items.append(item)

        items.sort(
            key=lambda item: (
                get_pressure_gpa(
                    item.data(Qt.UserRole + 1)
                )
                if get_pressure_gpa(
                    item.data(Qt.UserRole + 1)
                ) is not None
                else 999999
            )
        )

        spectra = []

        for item in items:

            filepath = item.data(Qt.UserRole)

            try:
                spectrum = self.get_loaded_spectrum(
                    filepath
                )

                spectrum.intensity = (
                    self.get_display_intensity(
                        filepath
                    )
                )

                spectra.append(
                    spectrum
                )

            except Exception as error:
                QMessageBox.warning(
                    self,
                    "Spectrum Error",
                    f"{item.text()}\n\n{error}",
                )
        return spectra

    def generate_stack_plot(self):

        spectra = self.get_checked_spectra()

        if not spectra:
            QMessageBox.information(
                self,
                "No Spectra Selected",
                "Check at least one spectrum.",
            )
            return

        self.stack_mode = True

        self.plot_widget.plot_stack(
            spectra,
            offset=self.current_offset(),
            normalize=self.normalize_checkbox.isChecked(),
        )

    def current_offset(self):

        return self.offset_slider.value() / 40.0

    def update_offset_label(self):

        value = self.current_offset()

        self.offset_value_label.setText(
            f"Offset: {value:.2f}"
        )

        self.refresh_stack_plot()

    def refresh_stack_plot(self, *_):

        if self.stack_mode:
            self.generate_stack_plot()

    def handle_checkbox_change(self, *_):

        if self.stack_mode:
            self.generate_stack_plot()

    def select_all_spectra(self):

        for row in range(self.spectra_list.count()):

            item = self.spectra_list.item(row)
            item.setCheckState(Qt.Checked)

    def return_to_single_view(self):

        self.stack_mode = False
        self.handle_spectrum_selection()

    def show_selected_metadata(self):

        item = self.spectra_list.currentItem()

        if item is None:
            self.metadata_box.clear()
            return

        filepath = item.data(Qt.UserRole)

        info = next(
            (
                entry
                for entry in self.spe_files
                if entry.filepath == filepath
            ),
            None,
        )

        if info is None:
            return

        text = (
            f"Filename: {info.filename}\n"
            f"File size: {info.file_size_kb:.2f} KB\n"
            f"SPE version: {info.spe_version:.3f}\n"
            f"X dimension: {info.x_dimension}\n"
            f"Y dimension: {info.y_dimension}\n"
            f"Frames: {info.frame_count}\n"
            f"Data type: {info.data_type_name}\n"
        )

        self.metadata_box.setPlainText(text)

    def apply_x_range(self):

        x_min = self.x_min_box.value()
        x_max = self.x_max_box.value()

        if x_min >= x_max:

            QMessageBox.warning(
                self,
                "Invalid X Range",
                "X minimum must be smaller than X maximum."
            )

            return

        self.plot_widget.setXRange(
            x_min,
            x_max,
            padding=0
        )

    def reset_x_range(self):

        self.plot_widget.enableAutoRange(
            axis="x"
        )

    def update_cosmic_threshold(self, value):

        threshold = value / 10.0

        self.cosmic_threshold_label.setText(
            f"Sensitivity threshold: {threshold:.1f}"
        )


    def find_cosmic_rays(self):

        if self.stack_mode:

            QMessageBox.information(
                self,
                "Single Spectrum Required",
                "Return to Single Spectrum view first."
            )

            return

        item = self.spectra_list.currentItem()

        if item is None:

            QMessageBox.information(
                self,
                "No Spectrum Selected",
                "Select a spectrum first."
            )

            return

        filepath = item.data(
            Qt.UserRole
        )

        try:

            spectrum = self.get_loaded_spectrum(
                filepath
            )

            threshold = (
                self.cosmic_threshold_slider.value()
                / 10.0
            )

            candidates = detect_cosmic_rays(
                spectrum.intensity,
                threshold=threshold,
                half_window=2
            )

            self.cosmic_candidates = list(
                candidates
            )

            self.cosmic_candidate_position = 0

            self.cosmic_status_label.setText(
                f"Candidates: {len(self.cosmic_candidates)}"
            )

            self.plot_widget.show_cosmic_candidates(
                spectrum,
                candidates
            )

            self.update_cosmic_position()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Cosmic Ray Detection Error",
                str(error)
            )

    def update_cosmic_position(self):

        if not self.cosmic_candidates:

            self.cosmic_position_label.setText(
                "Candidate: none"
            )

            return

        item = self.spectra_list.currentItem()

        if item is None:
            return

        filepath = item.data(
            Qt.UserRole
        )

        spectrum = self.get_loaded_spectrum(
            filepath
        )

        index = self.cosmic_candidates[
            self.cosmic_candidate_position
        ]

        raman_shift = spectrum.x[
            index
        ]

        self.cosmic_position_label.setText(
            f"Candidate "
            f"{self.cosmic_candidate_position + 1}"
            f" / {len(self.cosmic_candidates)}"
            f"   |   "
            f"{raman_shift:.2f} cm^-1"
        )

        self.plot_widget.highlight_cosmic_candidate(
            spectrum,
            self.cosmic_candidates,
            index
        )

        


    def next_cosmic_candidate(self):

        if not self.cosmic_candidates:
            return

        self.cosmic_candidate_position += 1

        if (
            self.cosmic_candidate_position
            >= len(self.cosmic_candidates)
        ):

            self.cosmic_candidate_position = 0

        self.update_cosmic_position()


    def previous_cosmic_candidate(self):

        if not self.cosmic_candidates:
            return

        self.cosmic_candidate_position -= 1

        if self.cosmic_candidate_position < 0:

            self.cosmic_candidate_position = (
                len(self.cosmic_candidates) - 1
            )

        self.update_cosmic_position()

    def keep_cosmic_candidate(self):

        if not self.cosmic_candidates:
            return

        self.next_cosmic_candidate()


    def remove_cosmic_candidate(self):

        if not self.cosmic_candidates:
            return

        item = self.spectra_list.currentItem()

        if item is None:
            return

        filepath = item.data(
            Qt.UserRole
        )

        spectrum = self.get_loaded_spectrum(
            filepath
        )

        if filepath not in self.processed_intensity:

            self.processed_intensity[filepath] = (
                spectrum.intensity.copy()
            )

        if filepath not in self.cosmic_removed_indices:

            self.cosmic_removed_indices[
                filepath
            ] = []

        index = self.cosmic_candidates[
            self.cosmic_candidate_position
        ]

        cleaned = replace_cosmic_ray(
            self.processed_intensity[filepath],
            index,
            half_window=2
        )

        self.processed_intensity[
            filepath
        ] = cleaned

        item.setText(
            item.text().replace(
                "  ✓ Cleaned",
                ""
            )
            + "  ✓ Cleaned"
        )

        self.cosmic_removed_indices[
            filepath
        ].append(
            int(index)
        )

        spectrum.intensity = cleaned

        self.find_cosmic_rays()


    def undo_cosmic_removals(self):

        item = self.spectra_list.currentItem()

        if item is None:
            return

        filepath = item.data(
            Qt.UserRole
        )

        spectrum = self.get_loaded_spectrum(
            filepath
        )

        # Reload untouched data from the original SPE file
        original = read_spe(
            filepath,
            row_method="sum",
            excitation_nm=523.0
        )

        # Restore the raw intensity
        spectrum.intensity = (
            original.intensity.copy()
        )

        # Remove the cleaned working copy
        self.processed_intensity.pop(
            filepath,
            None
        )

        # Remove the record of approved cosmic removals
        self.cosmic_removed_indices.pop(
            filepath,
            None
        )

        # Remove the visual Cleaned label
        item.setText(
            item.text().replace(
                "  ✓ Cleaned",
                ""
            )
        )

        # Re-run candidate detection on the restored raw spectrum
        self.find_cosmic_rays()

    def export_figure(self):

        items = []

        for row in range(
            self.spectra_list.count()
        ):

            item = self.spectra_list.item(
                row
            )

            if item.checkState() == Qt.Checked:
                items.append(item)

        if not items:

            QMessageBox.information(
                self,
                "No Spectra Selected",
                "Check at least one spectrum before exporting."
            )

            return

        def pressure_sort_key(item):

            filename = item.data(
                Qt.UserRole + 1
            )

            pressure = get_pressure_gpa(
                filename
            )

            if pressure is None:
                return 999999

            return pressure

        items.sort(
            key=pressure_sort_key
        )

        filepath, selected_filter = (
            QFileDialog.getSaveFileName(
                self,
                "Export Publication Figure",
                "raman_stack.png",
                (
                    "PNG Image (*.png);;"
                    "SVG Vector Graphic (*.svg);;"
                    "JPEG Image (*.jpg *.jpeg)"
                )
            )
        )

        if not filepath:
            return

        selected_filter_lower  (
            selected_filter.lower()
        )

        filepath_lower = filepath.lower()

        if "svg" in selected_filter_lower:

            if not filepath_lower.endswith(".svg"):
                filepath += ".svg"

        elif "jpeg" in selected_filter_lower:

            if not(
                filepath_lower.endswith(".jpg")
                or filepath_lower.endswith(".jpeg")
            ):
                filepath += ".jpg"

        else:

            if not filepath_lower.endswith(".png"):
                filepath += ".png"

        try:

            figure, axis = plt.subplots(
                figsize=(8.0, 10.0),
                facecolor="white"
            )

            axis.set_facecolor(
                "white"
            )

            offset = self.current_offset()

            normalize = (
                self.normalize_checkbox.isChecked()
            )

            plotted_count = 0

            for item in items:

                filepath_for_spectrum = item.data(
                    Qt.UserRole
                )

                filename = item.data(
                    Qt.UserRole + 1
                )

                if not filename:
                    filename = Path(
                        filepath_for_spectrum
                    ).name

                spectrum = self.get_loaded_spectrum(
                    filepath_for_spectrum
                )

                x = np.asarray(
                    spectrum.x,
                    dtype=float
                ).copy()

                y = np.asarray(
                    self.get_display_intensity(
                        filepath_for_spectrum
                    ),
                    dtype=float
                ).copy()

                valid = (
                    np.isfinite(x)
                    & np.isfinite(y)
                )

                x = x[valid]
                y = y[valid]

                if len(x) == 0:
                    continue

                if normalize:

                    y = y - np.min(y)

                    maximum = np.max(y)

                    if maximum > 0:
                        y = y / maximum

                vertical_shift = (
                    plotted_count * offset
                )

                plotted_y = (
                    y + vertical_shift
                )

                axis.plot(
                    x,
                    plotted_y,
                    color="black",
                    linewidth=0.9
                )

                pressure = get_pressure_gpa(
                    filename
                )

                pressure_point = get_pressure_point(
                    filename
                )

                if pressure is not None:

                    label_text = (
                        f"{pressure:.2f} GPa"
                    )

                elif pressure_point is not None:

                    label_text = pressure_point

                else:

                    label_text = Path(
                        filename
                    ).stem

                label_index = max(
                    0,
                    len(x) - 1
                )

                axis.annotate(
                    label_text,
                    xy=(
                        x[label_index],
                        plotted_y[label_index]
                    ),
                    xytext=(8, 0),
                    textcoords="offset points",
                    ha="left",
                    va="center",
                    fontsize=9,
                    color="black",
                    clip_on=False
                )

                plotted_count += 1

            if plotted_count == 0:

                plt.close(
                    figure
                )

                QMessageBox.warning(
                    self,
                    "Export Error",
                    "No valid spectra were available to export."
                )

                return

            x_min = self.x_min_box.value()
            x_max = self.x_max_box.value()

            if x_min < x_max:

                axis.set_xlim(
                    x_min,
                    x_max
                )

            axis.set_xlabel(
                r"Raman shift (cm$^{-1}$)",
                fontsize=12
            )

            if normalize:

                axis.set_ylabel(
                    "Normalized intensity + offset",
                    fontsize=12
                )

            else:

                axis.set_ylabel(
                    "Intensity + offset (a.u.)",
                    fontsize=12
                )

            axis.tick_params(
                axis="both",
                which="major",
                labelsize=10,
                direction="out",
                length=5,
                width=1.0,
                colors="black"
            )

            axis.spines["top"].set_visible(
                False
            )

            axis.spines["right"].set_visible(
                False
            )

            axis.spines["left"].set_linewidth(
                1.0
            )

            axis.spines["bottom"].set_linewidth(
                1.0
            )

            axis.grid(
                False
            )

            axis.margins(
                y=0.04
            )

            figure.subplots_adjust(
                left=0.14,
                right=0.78,
                bottom=0.11,
                top=0.97
            )

            extension = Path(
                filepath
            ).suffix.lower()

            if extension == ".svg":

                figure.savefig(
                    filepath,
                    format="svg",
                    facecolor="white",
                    bbox_inches="tight"
                )

            elif extension in (
                ".jpg",
                ".jpeg"
            ):

                figure.savefig(
                    filepath,
                    format="jpeg",
                    dpi=600,
                    facecolor="white",
                    bbox_inches="tight"
                )

            else:

                figure.savefig(
                    filepath,
                    format="png",
                    dpi=600,
                    facecolor="white",
                    bbox_inches="tight"
                )

            plt.close(
                figure
            )

            QMessageBox.information(
                self,
                "Export Complete",
                (
                    "Publication figure saved to:\n\n"
                    f"{filepath}"
                )
            )

        except Exception as error:

            plt.close(
                "all"
            )

            QMessageBox.critical(
                self,
                "Export Error",
                str(error)
            )
    
    def clear_spectra(self):

        self.stack_mode = False
        self.spe_files.clear()
        self.loaded_spectra.clear()
        self.spectra_list.clear()
        self.metadata_box.clear()
        self.plot_widget.clear()
