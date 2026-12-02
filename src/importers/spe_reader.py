from dataclasses import dataclass
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET

import numpy as np

from importers.spe_probe import inspect_spe_file


SPE_HEADER_SIZE = 4100
XML_FOOTER_OFFSET_LOCATION = 678


NUMPY_DTYPES = {
    0: np.dtype("<f4"),
    1: np.dtype("<i4"),
    2: np.dtype("<i2"),
    3: np.dtype("<u2"),
    5: np.dtype("<f8"),
    6: np.dtype("u1"),
    8: np.dtype("<u4"),
}


@dataclass
class SpectrumData:
    filepath: str
    filename: str
    x: np.ndarray
    intensity: np.ndarray
    detector_image: np.ndarray
    x_axis_source: str
    excitation_nm: float
    scattered_wavelength_nm: object
    metadata: object


def _read_xml_footer_offset(handle):

    handle.seek(
        XML_FOOTER_OFFSET_LOCATION
    )

    raw = handle.read(8)

    if len(raw) != 8:
        return None

    offset = struct.unpack(
        "<Q",
        raw
    )[0]

    if offset < SPE_HEADER_SIZE:
        return None

    return offset


def _read_xml_footer(
    handle,
    offset,
    file_size
):

    if offset is None:
        return None

    if offset >= file_size:
        return None

    handle.seek(offset)

    raw = handle.read()

    if not raw:
        return None

    return raw.decode(
        "utf-8",
        errors="ignore"
    )


def _parse_number_sequence(text):

    if not text:
        return None

    values = re.findall(
        r"[-+]?(?:\d*\.\d+|\d+\.?)"
        r"(?:[eE][-+]?\d+)?",
        text
    )

    if not values:
        return None

    try:

        return np.asarray(
            values,
            dtype=float
        )

    except ValueError:

        return None


def _extract_wavelength_axis_from_xml(
    xml_text,
    expected_length
):

    if not xml_text:
        return None

    try:

        root = ET.fromstring(
            xml_text
        )

    except ET.ParseError:

        return None

    candidate_names = (
        "wavelength",
        "wavelengths",
        "wavelengthmapping",
        "xaxis",
        "xvalues",
        "calibration",
    )

    candidates = []

    for element in root.iter():

        local_name = (
            element.tag
            .split("}")[-1]
            .lower()
        )

        if any(
            name in local_name
            for name in candidate_names
        ):

            values = _parse_number_sequence(
                element.text
            )

            if values is not None:
                candidates.append(values)

            for attribute_value in (
                element.attrib.values()
            ):

                values = _parse_number_sequence(
                    attribute_value
                )

                if values is not None:
                    candidates.append(values)

    for values in candidates:

        if len(values) == expected_length:
            return values

    return None


def wavelength_to_raman_shift(
    scattered_wavelength_nm,
    excitation_nm
):

    wavelengths = np.asarray(
        scattered_wavelength_nm,
        dtype=float
    )

    excitation_nm = float(
        excitation_nm
    )

    if excitation_nm <= 0:

        raise ValueError(
            "Excitation wavelength must be greater than zero."
        )

    if np.any(wavelengths <= 0):

        raise ValueError(
            "Scattered wavelengths must be greater than zero."
        )

    raman_shift = 1.0e7 * (
        (1.0 / excitation_nm)
        - (1.0 / wavelengths)
    )

    return raman_shift

def read_spe(
    filepath,
    row_method="sum",
    excitation_nm=523.0
):

    filepath = Path(
        filepath
    )

    metadata = inspect_spe_file(
        filepath
    )

    if metadata.spe_version < 3.0:

        raise ValueError(
            "This reader currently supports SPE 3.x files."
        )

    dtype = NUMPY_DTYPES.get(
        metadata.data_type_code
    )

    if dtype is None:

        raise ValueError(
            "Unsupported SPE data type code: "
            f"{metadata.data_type_code}"
        )

    point_count = (
        metadata.x_dimension
        * metadata.y_dimension
        * metadata.frame_count
    )

    file_size = (
        filepath.stat().st_size
    )

    with filepath.open(
        "rb"
    ) as handle:

        xml_offset = (
            _read_xml_footer_offset(
                handle
            )
        )

        handle.seek(
            SPE_HEADER_SIZE
        )

        raw_data = np.fromfile(
            handle,
            dtype=dtype,
            count=point_count
        )

        xml_text = (
            _read_xml_footer(
                handle,
                xml_offset,
                file_size
            )
        )

    if raw_data.size != point_count:

        raise ValueError(
            "Detector data size does not match "
            "the SPE header."
        )

    image_stack = raw_data.reshape(
        metadata.frame_count,
        metadata.y_dimension,
        metadata.x_dimension
    )

    detector_image = (
        image_stack[0]
        .astype(float)
    )

    if row_method == "sum":

        intensity = (
            detector_image
            .sum(axis=0)
        )

    elif row_method == "mean":

        intensity = (
            detector_image
            .mean(axis=0)
        )

    elif row_method == "median":

        intensity = np.median(
            detector_image,
            axis=0
        )

    else:

        raise ValueError(
            "row_method must be "
            "'sum', 'mean', or 'median'."
        )

    wavelength_axis = (
        _extract_wavelength_axis_from_xml(
            xml_text,
            metadata.x_dimension
        )
    )

    if wavelength_axis is not None:

        scattered_wavelength_nm = (
            np.asarray(
                wavelength_axis,
                dtype=float
            )
        )

        x = wavelength_to_raman_shift(
            scattered_wavelength_nm,
            excitation_nm
        )

        x_axis_source = (
            "Raman shift converted from "
            "SPE wavelength calibration"
        )

    else:

        scattered_wavelength_nm = None

        x = np.arange(
            metadata.x_dimension,
            dtype=float
        )

        x_axis_source = (
            "Detector pixel"
        )

    return SpectrumData(
        filepath=str(filepath),
        filename=filepath.name,
        x=x,
        intensity=intensity,
        detector_image=detector_image,
        x_axis_source=x_axis_source,
        excitation_nm=float(
            excitation_nm
        ),
        scattered_wavelength_nm=(
            scattered_wavelength_nm
        ),
        metadata=metadata
    )
