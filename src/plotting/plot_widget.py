import numpy as np
import pyqtgraph as pg


class RamanPlotWidget(pg.PlotWidget):

    def __init__(self):
        super().__init__()

        self.setBackground("#111827")

        self.showGrid(
            x=True,
            y=True,
            alpha=0.15
        )

        self.setLabel(
            "bottom",
            "Raman Shift / Detector Pixel"
        )

        self.setLabel(
            "left",
            "Intensity",
            units="a.u."
        )

        self.setTitle("DAC Raman Studio")

    def plot_spectrum(self, spectrum):

        self.clear()

        self.plot(
            spectrum.x,
            spectrum.intensity,
            pen=pg.mkPen(
                color="#8BC5FF",
                width=1.5
            )
        )

        if spectrum.x_axis_source == "SPE XML calibration":

            self.setLabel(
                "bottom",
                "Raman Shift",
                units="cm^-1"
            )

        else:

            self.setLabel(
                "bottom",
                "Detector Pixel"
            )

        self.setLabel(
            "left",
            "Intensity",
            units="a.u."
        )

        self.setTitle(
            spectrum.filename
        )

        self.enableAutoRange()

    def plot_stack(
        self,
        spectra,
        offset=1.0,
        normalize=True
    ):

        self.clear()

        if not spectra:
            self.setTitle(
                "No spectra selected"
            )
            return

        colors = [
            "#8BC5FF",
            "#91BDE8",
            "#9AB4D1",
            "#A3ACBA",
            "#B58AD8",
            "#A783A9",
            "#986B91",
            "#89537A",
            "#7A4D6D"
        ]

        for index, spectrum in enumerate(spectra):

            x = np.asarray(
                spectrum.x,
                dtype=float
            )

            y = np.asarray(
                spectrum.intensity,
                dtype=float
            ).copy()

            valid = (
                np.isfinite(x)
                & np.isfinite(y)
            )

            x = x[valid]
            y = y[valid]

            if len(y) == 0:
                continue

            if normalize:

                y = y - np.min(y)

                maximum = np.max(y)

                if maximum > 0:
                    y = y / maximum

            stacked_y = (
                y
                + index * offset
            )

            color = colors[
                index % len(colors)
            ]

            self.plot(
                x,
                stacked_y,
                pen=pg.mkPen(
                    color=color,
                    width=1.25
                )
            )

        first = spectra[0]

        if first.x_axis_source == "SPE XML calibration":

            self.setLabel(
                "bottom",
                "Raman Shift",
                units="cm^-1"
            )

        else:

            self.setLabel(
                "bottom",
                "Detector Pixel"
            )

        self.setLabel(
            "left",
            "Normalized Intensity + Offset"
        )

        self.setTitle(
            "Stacked Raman Spectra"
        )

        self.enableAutoRange()

    def show_cosmic_candidates(
        self,
        spectrum,
        candidate_indices
    ):

        self.plot_spectrum(
            spectrum
        )

        if len(candidate_indices) == 0:
            return

        x_values = spectrum.x[
            candidate_indices
        ]

        y_values = spectrum.intensity[
            candidate_indices
        ]

        self.plot(
            x_values,
            y_values,
            pen=None,
            symbol="o",
            symbolSize=10,
            symbolBrush="#B58AD8",
            symbolPen="#FFFFFF"
        )

    def highlight_cosmic_candidate(
        self,
        spectrum,
        candidate_indices,
        active_index
    ):

        self.plot_spectrum(
            spectrum
        )

        if len(candidate_indices) == 0:
            return

        candidate_indices = np.asarray(
            candidate_indices,
            dtype=int
        )

        self.plot(
            spectrum.x[candidate_indices],
            spectrum.intensity[candidate_indices],
            pen=None,
            symbol="o",
            symbolSize=7,
            symbolBrush="#B58AD8",
            symbolPen=None
        )

        if active_index is None:
            return

        active_index = int(
            active_index
        )

        self.plot(
            [spectrum.x[active_index]],
            [spectrum.intensity[active_index]],
            pen=None,
            symbol="o",
            symbolSize=14,
            symbolBrush="#8BC5FF",
            symbolPen="#FFFFFF"
        )
