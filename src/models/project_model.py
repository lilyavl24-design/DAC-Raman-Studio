from pathlib import Path

import numpy as np

from importers.spe_reader import read_spe
from app.experiment_rules import (
    get_dac_number,
    get_pressure_point,
    get_pressure_gpa,
)


class ProjectModel:

    STAGE_RAW = "raw"
    STAGE_COSMIC = "cosmic_cleaned"
    STAGE_BASELINE = "baseline_corrected"

    def __init__(
        self,
        name="Untitled Project",
        excitation_nm=523.0
    ):

        self.name = name

        self.excitation_nm = float(
            excitation_nm
        )

        # ---------------------------------------------
        # Spectrum identity and ordering
        # ---------------------------------------------

        self.filepaths = []

        self.checked = {}

        # ---------------------------------------------
        # Imported spectrum objects
        # ---------------------------------------------

        self.spectra = {}

        # ---------------------------------------------
        # Processing stages
        # ---------------------------------------------

        self.cosmic_cleaned = {}

        self.baseline_corrected = {}

        # Keep the calculated baseline separately
        # so it can be plotted later.
        self.baselines = {}

        # ---------------------------------------------
        # Processing history
        # ---------------------------------------------

        self.cosmic_removed_indices = {}

        self.baseline_settings = {}

        # ---------------------------------------------
        # Peak-analysis results
        # ---------------------------------------------

        self.peak_windows = {}

        self.peak_candidates = {}

        self.peak_fits = {}

        self.tracked_peaks = {}

        # ---------------------------------------------
        # Figure settings
        # ---------------------------------------------

        self.stack_settings = {
            "normalize": True,
            "offset": 1.0,
            "x_min": 200.0,
            "x_max": 1000.0,
        }

        # ---------------------------------------------
        # Future project-file state
        # ---------------------------------------------

        self.project_filepath = None

        self.modified = False

    # =================================================
    # PROJECT STATE
    # =================================================

    def mark_modified(self):

        self.modified = True

    def mark_saved(self):

        self.modified = False

    # =================================================
    # IMPORT / SPECTRUM ACCESS
    # =================================================

    def add_file(
        self,
        filepath
    ):

        filepath = str(
            Path(filepath)
        )

        if filepath in self.filepaths:
            return

        self.filepaths.append(
            filepath
        )

        self.checked[
            filepath
        ] = True

        self.mark_modified()

    def remove_file(
        self,
        filepath
    ):

        filepath = str(
            Path(filepath)
        )

        if filepath in self.filepaths:

            self.filepaths.remove(
                filepath
            )

        self.checked.pop(
            filepath,
            None
        )

        self.spectra.pop(
            filepath,
            None
        )

        self.cosmic_cleaned.pop(
            filepath,
            None
        )

        self.baseline_corrected.pop(
            filepath,
            None
        )

        self.baselines.pop(
            filepath,
            None
        )

        self.cosmic_removed_indices.pop(
            filepath,
            None
        )

        self.baseline_settings.pop(
            filepath,
            None
        )

        self.mark_modified()

    def clear(self):

        self.filepaths.clear()

        self.checked.clear()

        self.spectra.clear()

        self.cosmic_cleaned.clear()

        self.baseline_corrected.clear()

        self.baselines.clear()

        self.cosmic_removed_indices.clear()

        self.baseline_settings.clear()

        self.peak_candidates.clear()

        self.peak_fits.clear()

        self.tracked_peaks.clear()

        self.mark_modified()

    def get_spectrum(
        self,
        filepath
    ):

        filepath = str(
            Path(filepath)
        )

        if filepath not in self.spectra:

            spectrum = read_spe(
                filepath,
                row_method="sum",
                excitation_nm=self.excitation_nm
            )

            self.spectra[
                filepath
            ] = spectrum

        return self.spectra[
            filepath
        ]

    # =================================================
    # CHECKBOX STATE
    # =================================================

    def set_checked(
        self,
        filepath,
        checked
    ):

        filepath = str(
            Path(filepath)
        )

        self.checked[
            filepath
        ] = bool(
            checked
        )

        self.mark_modified()

    def is_checked(
        self,
        filepath
    ):

        return self.checked.get(
            str(Path(filepath)),
            True
        )

    # =================================================
    # PROCESSING STAGES
    # =================================================

    def available_stage(
        self,
        filepath
    ):

        filepath = str(
            Path(filepath)
        )

        if filepath in self.baseline_corrected:

            return self.STAGE_BASELINE

        if filepath in self.cosmic_cleaned:

            return self.STAGE_COSMIC

        return self.STAGE_RAW

    def get_intensity(
        self,
        filepath,
        stage="best"
    ):

        filepath = str(
            Path(filepath)
        )

        spectrum = self.get_spectrum(
            filepath
        )

        if stage == "best":

            stage = self.available_stage(
                filepath
            )

        if stage == self.STAGE_BASELINE:

            if filepath in self.baseline_corrected:

                return self.baseline_corrected[
                    filepath
                ].copy()

        if stage == self.STAGE_COSMIC:

            if filepath in self.cosmic_cleaned:

                return self.cosmic_cleaned[
                    filepath
                ].copy()

        return np.asarray(
            spectrum.intensity,
            dtype=float
        ).copy()

    # =================================================
    # COSMIC-RAY PROCESSING
    # =================================================

    def set_cosmic_cleaned(
        self,
        filepath,
        intensity,
        removed_indices=None
    ):

        filepath = str(
            Path(filepath)
        )

        self.cosmic_cleaned[
            filepath
        ] = np.asarray(
            intensity,
            dtype=float
        ).copy()

        if removed_indices is None:

            removed_indices = []

        self.cosmic_removed_indices[
            filepath
        ] = [
            int(index)
            for index in removed_indices
        ]

        # Downstream processing becomes stale.
        self.baseline_corrected.pop(
            filepath,
            None
        )

        self.baselines.pop(
            filepath,
            None
        )

        self.peak_fits.clear()

        self.tracked_peaks.clear()

        self.mark_modified()

    def reset_cosmic_cleaned(
        self,
        filepath
    ):

        filepath = str(
            Path(filepath)
        )

        self.cosmic_cleaned.pop(
            filepath,
            None
        )

        self.cosmic_removed_indices.pop(
            filepath,
            None
        )

        self.baseline_corrected.pop(
            filepath,
            None
        )

        self.baselines.pop(
            filepath,
            None
        )

        self.peak_fits.clear()

        self.tracked_peaks.clear()

        self.mark_modified()

    # =================================================
    # BASELINE PROCESSING
    # =================================================

    def set_baseline_corrected(
        self,
        filepath,
        baseline,
        corrected,
        settings=None
    ):

        filepath = str(
            Path(filepath)
        )

        self.baselines[
            filepath
        ] = np.asarray(
            baseline,
            dtype=float
        ).copy()

        self.baseline_corrected[
            filepath
        ] = np.asarray(
            corrected,
            dtype=float
        ).copy()

        if settings is None:
            settings = {}

        self.baseline_settings[
            filepath
        ] = dict(
            settings
        )

        self.peak_fits.clear()

        self.tracked_peaks.clear()

        self.mark_modified()

    def reset_baseline(
        self,
        filepath
    ):

        filepath = str(
            Path(filepath)
        )

        self.baselines.pop(
            filepath,
            None
        )

        self.baseline_corrected.pop(
            filepath,
            None
        )

        self.baseline_settings.pop(
            filepath,
            None
        )

        self.peak_fits.clear()

        self.tracked_peaks.clear()

        self.mark_modified()

    # =================================================
    # PRESSURE / METADATA HELPERS
    # =================================================

    def get_pressure(
        self,
        filepath
    ):

        return get_pressure_gpa(
            filepath
        )

    def get_pressure_point(
        self,
        filepath
    ):

        return get_pressure_point(
            filepath
        )

    def get_dac_number(
        self,
        filepath
    ):

        return get_dac_number(
            filepath
        )

    # =================================================
    # ORDERED DATASETS
    # =================================================

    def checked_filepaths(
        self
    ):

        selected = [
            filepath
            for filepath in self.filepaths
            if self.is_checked(filepath)
        ]

        selected.sort(
            key=self._pressure_sort_key
        )

        return selected

    def _pressure_sort_key(
        self,
        filepath
    ):

        pressure = self.get_pressure(
            filepath
        )

        if pressure is None:
            pressure = float("inf")

        return (
            pressure,
            Path(filepath).name.lower()
        )

    def datasets(
        self,
        stage="best"
    ):

        output = []

        for filepath in self.checked_filepaths():

            spectrum = self.get_spectrum(
                filepath
            )

            output.append(
                {
                    "filepath": filepath,
                    "filename": Path(
                        filepath
                    ).name,
                    "pressure": self.get_pressure(
                        filepath
                    ),
                    "pressure_point": (
                        self.get_pressure_point(
                            filepath
                        )
                    ),
                    "x": np.asarray(
                        spectrum.x,
                        dtype=float
                    ).copy(),
                    "intensity": (
                        self.get_intensity(
                            filepath,
                            stage=stage
                        )
                    ),
                    "stage": (
                        self.available_stage(
                            filepath
                        )
                        if stage == "best"
                        else stage
                    ),
                }
            )

        return output
