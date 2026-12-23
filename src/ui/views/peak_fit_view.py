import numpy as np
import pyqtgraph as pg

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from processing.multi_peak_fitting import detect_candidates, fit_multiple_peaks
from ui.collapsible_section import CollapsibleSection


CLASSIFICATIONS = [
    'Unclassified',
    'Confident sample peak',
    'Probable sample peak',
    'Possible silicone-oil feature',
    'Diamond contribution',
    'Ruby contribution',
    'Rhenium contribution',
    'Ambiguous / unresolved',
]


class PeakFitView(QWidget):

    def __init__(self, model, parent=None):
        super().__init__(parent)
        self.model = model
        self.candidates = []
        self.candidate_position = 0
        self.current_fit = None
        self._building_spectrum_list = False
        self.build_interface()

    def build_interface(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(8)

        plot_splitter = QSplitter(Qt.Vertical)
        main_layout.addWidget(plot_splitter, 4)

        self.fit_plot = pg.PlotWidget()
        self.fit_plot.setBackground('#111827')
        self.fit_plot.showGrid(x=True, y=True, alpha=0.15)
        self.fit_plot.setLabel('bottom', 'Raman Shift', units='cm^-1')
        self.fit_plot.setLabel('left', 'Intensity', units='a.u.')
        self.fit_plot.setTitle('Multi-Peak Fit')
        plot_splitter.addWidget(self.fit_plot)

        self.residual_plot = pg.PlotWidget()
        self.residual_plot.setBackground('#111827')
        self.residual_plot.showGrid(x=True, y=True, alpha=0.15)
        self.residual_plot.setLabel('bottom', 'Raman Shift', units='cm^-1')
        self.residual_plot.setLabel('left', 'Residual')
        self.residual_plot.setTitle('Fit Residual')
        plot_splitter.addWidget(self.residual_plot)
        plot_splitter.setSizes([590, 210])

        controls_scroll = QScrollArea()
        controls_scroll.setWidgetResizable(True)
        controls_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        controls_container = QWidget()
        controls_layout = QVBoxLayout(controls_container)
        controls_layout.setContentsMargins(4, 4, 4, 4)
        controls_layout.setSpacing(8)
        controls_scroll.setWidget(controls_container)
        main_layout.addWidget(controls_scroll, 1)

        self.spectrum_section = CollapsibleSection('Spectrum', expanded=True)
        self.detection_section = CollapsibleSection('Peak Detection', expanded=True)
        self.review_section = CollapsibleSection('Candidate Review', expanded=True)
        self.model_section = CollapsibleSection('Fit Model', expanded=True)
        self.results_section = CollapsibleSection('Fitted Peaks', expanded=True)

        for section in (
            self.spectrum_section,
            self.detection_section,
            self.review_section,
            self.model_section,
            self.results_section,
        ):
            controls_layout.addWidget(section)
        controls_layout.addStretch()

        self.spectrum_combo = QComboBox()
        self.spectrum_combo.currentIndexChanged.connect(self.spectrum_changed)
        self.spectrum_section.add_widget(self.spectrum_combo)

        self.refresh_button = QPushButton('Refresh Spectra')
        self.refresh_button.clicked.connect(self.refresh_spectra)
        self.spectrum_section.add_widget(self.refresh_button)

        self.stage_label = QLabel('Processing stage: none')
        self.spectrum_section.add_widget(self.stage_label)

        self.detection_section.add_widget(QLabel('Fit range minimum'))
        self.fit_min_box = QDoubleSpinBox()
        self.fit_min_box.setRange(-1000.0, 10000.0)
        self.fit_min_box.setDecimals(2)
        self.fit_min_box.setValue(200.0)
        self.fit_min_box.setSuffix(' cm^-1')
        self.detection_section.add_widget(self.fit_min_box)

        self.detection_section.add_widget(QLabel('Fit range maximum'))
        self.fit_max_box = QDoubleSpinBox()
        self.fit_max_box.setRange(-1000.0, 10000.0)
        self.fit_max_box.setDecimals(2)
        self.fit_max_box.setValue(1000.0)
        self.fit_max_box.setSuffix(' cm^-1')
        self.detection_section.add_widget(self.fit_max_box)

        self.detection_section.add_widget(QLabel('Sensitivity: lower finds more peaks'))
        self.prominence_box = QDoubleSpinBox()
        self.prominence_box.setRange(0.001, 1.0)
        self.prominence_box.setDecimals(3)
        self.prominence_box.setSingleStep(0.005)
        self.prominence_box.setValue(0.03)
        self.detection_section.add_widget(self.prominence_box)

        self.detection_section.add_widget(QLabel('Minimum point separation'))
        self.distance_box = QSpinBox()
        self.distance_box.setRange(1, 200)
        self.distance_box.setValue(5)
        self.detection_section.add_widget(self.distance_box)

        self.detect_button = QPushButton('Detect Candidate Peaks')
        self.detect_button.clicked.connect(self.detect_peaks)
        self.detection_section.add_widget(self.detect_button)

        self.candidate_status_label = QLabel('Candidates: not scanned')
        self.review_section.add_widget(self.candidate_status_label)

        self.candidate_position_label = QLabel('Candidate: none')
        self.candidate_position_label.setWordWrap(True)
        self.review_section.add_widget(self.candidate_position_label)

        navigation = QWidget()
        navigation_layout = QHBoxLayout(navigation)
        navigation_layout.setContentsMargins(0, 0, 0, 0)
        navigation_layout.setSpacing(5)
        previous_button = QPushButton('Previous')
        previous_button.clicked.connect(self.previous_candidate)
        next_button = QPushButton('Next')
        next_button.clicked.connect(self.next_candidate)
        navigation_layout.addWidget(previous_button)
        navigation_layout.addWidget(next_button)
        self.review_section.add_widget(navigation)

        decisions = QWidget()
        decisions_layout = QHBoxLayout(decisions)
        decisions_layout.setContentsMargins(0, 0, 0, 0)
        decisions_layout.setSpacing(5)
        keep_button = QPushButton('Keep')
        keep_button.clicked.connect(self.keep_candidate)
        ignore_button = QPushButton('Ignore')
        ignore_button.clicked.connect(self.ignore_candidate)
        decisions_layout.addWidget(keep_button)
        decisions_layout.addWidget(ignore_button)
        self.review_section.add_widget(decisions)

        self.classification_combo = QComboBox()
        self.classification_combo.addItems(CLASSIFICATIONS)
        self.classification_combo.currentTextChanged.connect(
            self.classification_changed
        )
        self.review_section.add_widget(self.classification_combo)

        self.model_combo = QComboBox()
        self.model_combo.addItems(['Pseudo-Voigt', 'Gaussian', 'Lorentzian'])
        self.model_section.add_widget(self.model_combo)

        self.fit_button = QPushButton('Fit Accepted Peaks')
        self.fit_button.clicked.connect(self.fit_accepted_peaks)
        self.model_section.add_widget(self.fit_button)

        self.approve_button = QPushButton('Approve Multi-Peak Fit')
        self.approve_button.clicked.connect(self.approve_fit)
        self.model_section.add_widget(self.approve_button)

        self.clear_button = QPushButton('Clear Fit and Candidates')
        self.clear_button.clicked.connect(self.clear_analysis)
        self.model_section.add_widget(self.clear_button)

        self.fit_summary_label = QLabel('No multi-peak fit previewed.')
        self.fit_summary_label.setWordWrap(True)
        self.results_section.add_widget(self.fit_summary_label)

        self.results_table = QTableWidget(0, 5)
        self.results_table.setHorizontalHeaderLabels(
            ['Center', 'FWHM', 'Height', 'Area', 'Classification']
        )
        self.results_table.setMinimumHeight(220)
        self.results_section.add_widget(self.results_table)

        self.refresh_spectra()

    def refresh_spectra(self):
        current_path = self.spectrum_combo.currentData()
        self._building_spectrum_list = True
        self.spectrum_combo.blockSignals(True)
        self.spectrum_combo.clear()
        for filepath in self.model.checked_filepaths():
            pressure = self.model.get_pressure(filepath)
            point = self.model.get_pressure_point(filepath) or ''
            label = filepath if pressure is None else f'{pressure:.2f} GPa | {point}'
            self.spectrum_combo.addItem(label, filepath)
        if current_path:
            index = self.spectrum_combo.findData(current_path)
            if index >= 0:
                self.spectrum_combo.setCurrentIndex(index)
        self.spectrum_combo.blockSignals(False)
        self._building_spectrum_list = False
        self.spectrum_changed()

    def spectrum_changed(self):
        if self._building_spectrum_list:
            return
        self.candidates = []
        self.candidate_position = 0
        self.current_fit = None
        self.candidate_status_label.setText('Candidates: not scanned')
        self.candidate_position_label.setText('Candidate: none')
        self.results_table.setRowCount(0)
        self.fit_summary_label.setText('No multi-peak fit previewed.')
        self.draw_processed_spectrum()

    def current_data(self):
        filepath = self.spectrum_combo.currentData()
        if not filepath:
            return None, None, None
        spectrum = self.model.get_spectrum(filepath)
        intensity = self.model.get_intensity(filepath, stage='best')
        return filepath, spectrum, intensity

    def draw_processed_spectrum(self):
        filepath, spectrum, intensity = self.current_data()
        self.fit_plot.clear()
        self.residual_plot.clear()
        if filepath is None:
            self.stage_label.setText('Processing stage: none')
            return
        self.stage_label.setText(
            f'Processing stage: {self.model.available_stage(filepath)}'
        )
        self.fit_plot.plot(
            spectrum.x,
            intensity,
            pen=pg.mkPen('#8BC5FF', width=1.1),
        )
        self.fit_plot.enableAutoRange()
        self.draw_candidate_markers()

    def detect_peaks(self):
        filepath, spectrum, intensity = self.current_data()
        if filepath is None:
            QMessageBox.information(self, 'No Spectrum', 'Choose a spectrum first.')
            return
        x_min = self.fit_min_box.value()
        x_max = self.fit_max_box.value()
        if x_min >= x_max:
            QMessageBox.warning(
                self,
                'Invalid Range',
                'Fit range minimum must be smaller than maximum.',
            )
            return
        self.candidates = detect_candidates(
            x=spectrum.x,
            intensity=intensity,
            x_min=x_min,
            x_max=x_max,
            prominence_fraction=self.prominence_box.value(),
            minimum_distance=self.distance_box.value(),
        )
        self.candidate_position = 0
        self.current_fit = None
        self.candidate_status_label.setText(
            f'Candidates: {len(self.candidates)} | Accepted: {self.accepted_count()}'
        )
        self.draw_processed_spectrum()
        self.update_candidate_display()

    def accepted_count(self):
        return sum(bool(item.get('accepted', True)) for item in self.candidates)

    def draw_candidate_markers(self):
        if not self.candidates:
            return
        filepath, spectrum, intensity = self.current_data()
        x = np.asarray(spectrum.x, dtype=float)
        y = np.asarray(intensity, dtype=float)
        accepted_x, accepted_y = [], []
        ignored_x, ignored_y = [], []
        for candidate in self.candidates:
            index = int(np.argmin(np.abs(x - candidate['position'])))
            if candidate.get('accepted', True):
                accepted_x.append(x[index])
                accepted_y.append(y[index])
            else:
                ignored_x.append(x[index])
                ignored_y.append(y[index])
        if accepted_x:
            self.fit_plot.plot(
                accepted_x,
                accepted_y,
                pen=None,
                symbol='o',
                symbolSize=8,
                symbolBrush='#B58AD8',
                symbolPen='#FFFFFF',
            )
        if ignored_x:
            self.fit_plot.plot(
                ignored_x,
                ignored_y,
                pen=None,
                symbol='x',
                symbolSize=8,
                symbolPen='#6B7280',
            )
        if self.candidates:
            candidate = self.candidates[self.candidate_position]
            index = int(np.argmin(np.abs(x - candidate['position'])))
            self.fit_plot.plot(
                [x[index]],
                [y[index]],
                pen=None,
                symbol='o',
                symbolSize=15,
                symbolBrush='#8BC5FF',
                symbolPen='#FFFFFF',
            )

    def update_candidate_display(self):
        if not self.candidates:
            self.candidate_position_label.setText('Candidate: none')
            return
        candidate = self.candidates[self.candidate_position]
        state = 'Keep' if candidate.get('accepted', True) else 'Ignore'
        classification = candidate.get('classification', 'unclassified')
        self.candidate_position_label.setText(
            f"Candidate {self.candidate_position + 1} / {len(self.candidates)} | "
            f"{candidate['position']:.2f} cm^-1 | {state}\n"
            f"Prominence: {candidate['prominence']:.3g} | {classification}"
        )
        self.classification_combo.blockSignals(True)
        display = next(
            (item for item in CLASSIFICATIONS if item.lower() == classification.lower()),
            'Unclassified',
        )
        self.classification_combo.setCurrentText(display)
        self.classification_combo.blockSignals(False)
        self.candidate_status_label.setText(
            f'Candidates: {len(self.candidates)} | Accepted: {self.accepted_count()}'
        )

    def next_candidate(self):
        if not self.candidates:
            return
        self.candidate_position = (self.candidate_position + 1) % len(self.candidates)
        self.draw_processed_spectrum()
        self.update_candidate_display()

    def previous_candidate(self):
        if not self.candidates:
            return
        self.candidate_position = (self.candidate_position - 1) % len(self.candidates)
        self.draw_processed_spectrum()
        self.update_candidate_display()

    def keep_candidate(self):
        if not self.candidates:
            return
        self.candidates[self.candidate_position]['accepted'] = True
        self.draw_processed_spectrum()
        self.update_candidate_display()

    def ignore_candidate(self):
        if not self.candidates:
            return
        self.candidates[self.candidate_position]['accepted'] = False
        self.draw_processed_spectrum()
        self.update_candidate_display()

    def classification_changed(self, text):
        if not self.candidates:
            return
        self.candidates[self.candidate_position]['classification'] = text.lower()
        self.update_candidate_display()

    def fit_accepted_peaks(self):
        filepath, spectrum, intensity = self.current_data()
        if filepath is None:
            QMessageBox.information(self, 'No Spectrum', 'Choose a spectrum first.')
            return
        if self.accepted_count() == 0:
            QMessageBox.information(
                self,
                'No Accepted Peaks',
                'Detect peaks and keep at least one candidate first.',
            )
            return
        try:
            result = fit_multiple_peaks(
                x=spectrum.x,
                intensity=intensity,
                candidates=self.candidates,
                x_min=self.fit_min_box.value(),
                x_max=self.fit_max_box.value(),
                model=self.model_combo.currentText().lower(),
            )
        except Exception as error:
            QMessageBox.critical(self, 'Multi-Peak Fit Error', str(error))
            return
        self.current_fit = result
        self.draw_fit(result)
        self.populate_results(result)

    def draw_fit(self, result):
        self.fit_plot.clear()
        self.fit_plot.plot(
            result['x'], result['y'], pen=pg.mkPen('#8BC5FF', width=1.0)
        )
        for component in result['components']:
            self.fit_plot.plot(
                result['x'],
                component + result['offset'],
                pen=pg.mkPen('#7A4D6D', width=1.0),
            )
        self.fit_plot.plot(
            result['x'], result['fit_y'], pen=pg.mkPen('#FFFFFF', width=2.2)
        )
        for peak in result['peaks']:
            y_value = float(np.interp(peak['center'], result['x'], result['fit_y']))
            self.fit_plot.plot(
                [peak['center']],
                [y_value],
                pen=None,
                symbol='o',
                symbolSize=10,
                symbolBrush='#B58AD8',
                symbolPen='#FFFFFF',
            )
        self.fit_plot.setXRange(
            self.fit_min_box.value(), self.fit_max_box.value(), padding=0.03
        )
        self.residual_plot.clear()
        self.residual_plot.plot(
            result['x'],
            result['residuals'],
            pen=pg.mkPen('#8BC5FF', width=1.0),
        )
        self.residual_plot.addLine(y=0.0, pen=pg.mkPen('#7A4D6D', width=1))
        self.residual_plot.setXRange(
            self.fit_min_box.value(), self.fit_max_box.value(), padding=0.03
        )

    def populate_results(self, result):
        peaks = result['peaks']
        self.results_table.setRowCount(len(peaks))
        for row, peak in enumerate(peaks):
            values = [
                f"{peak['center']:.3f}",
                f"{peak['fwhm']:.3f}",
                f"{peak['height']:.5g}",
                f"{peak['area']:.5g}",
                peak['classification'],
            ]
            for column, value in enumerate(values):
                self.results_table.setItem(row, column, QTableWidgetItem(value))
        self.results_table.resizeColumnsToContents()
        self.fit_summary_label.setText(
            f"Model: {result['model']} | Fitted peaks: {len(peaks)} | "
            f"Optimizer success: {result['success']} | Cost: {result['cost']:.5g}"
        )

    def approve_fit(self):
        filepath, _, _ = self.current_data()
        if filepath is None or self.current_fit is None:
            QMessageBox.information(
                self, 'No Fit Preview', 'Fit the accepted peaks before approving.'
            )
            return
        pressure = self.model.get_pressure(filepath)
        point = self.model.get_pressure_point(filepath)
        stage = self.model.available_stage(filepath)
        key = f"multi|{filepath}|{self.fit_min_box.value():.2f}|{self.fit_max_box.value():.2f}"
        self.model.peak_fits[key] = {
            'kind': 'multi-peak',
            'filepath': filepath,
            'pressure': pressure,
            'pressure_point': point,
            'stage': stage,
            'model': self.current_fit['model'],
            'window': [self.fit_min_box.value(), self.fit_max_box.value()],
            'peaks': [dict(peak) for peak in self.current_fit['peaks']],
            'candidates': [dict(candidate) for candidate in self.candidates],
            'cost': self.current_fit['cost'],
            'success': self.current_fit['success'],
        }
        self.model.mark_modified()
        QMessageBox.information(
            self,
            'Multi-Peak Fit Approved',
            f"Saved {len(self.current_fit['peaks'])} fitted peaks for this spectrum.",
        )

    def clear_analysis(self):
        self.candidates = []
        self.candidate_position = 0
        self.current_fit = None
        self.candidate_status_label.setText('Candidates: not scanned')
        self.candidate_position_label.setText('Candidate: none')
        self.results_table.setRowCount(0)
        self.fit_summary_label.setText('No multi-peak fit previewed.')
        self.draw_processed_spectrum()
