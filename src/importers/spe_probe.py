from dataclasses import dataclass
from pathlib import Path
import struct


SPE_DATA_TYPES = {
    0: "float32",
    1: "int32",
    2: "int16",
    3: "uint16",
    5: "float64",
    6: "uint8",
    8: "uint32",
}


@dataclass
class SPEHeaderInfo:
    filepath: str
    filename: str
    file_size_bytes: int
    spe_version: float
    x_dimension: int
    y_dimension: int
    frame_count: int
    data_type_code: int
    data_type_name: str

    @property
    def file_size_kb(self):
        return self.file_size_bytes / 1024


def _read_value(handle, offset, format_code):
    handle.seek(offset)
    size = struct.calcsize(format_code)
    raw = handle.read(size)

    if len(raw) != size:
        raise ValueError(
            f"Could not read {size} bytes at offset {offset}."
        )

    return struct.unpack("<" + format_code, raw)[0]


def inspect_spe_file(filepath):
    """
    Reads basic header information from a Princeton Instruments SPE file.

    This does not modify the source file.
    """

    filepath = Path(filepath)

    if filepath.suffix.lower() != ".spe":
        raise ValueError("Selected file is not an SPE file.")

    if not filepath.exists():
        raise FileNotFoundError(filepath)

    file_size = filepath.stat().st_size

    with filepath.open("rb") as handle:
        # Common Princeton Instruments SPE header offsets
        x_dimension = _read_value(handle, 42, "H")
        data_type_code = _read_value(handle, 108, "h")
        y_dimension = _read_value(handle, 656, "H")
        frame_count = _read_value(handle, 1446, "i")
        spe_version = _read_value(handle, 1992, "f")

    return SPEHeaderInfo(
        filepath=str(filepath),
        filename=filepath.name,
        file_size_bytes=file_size,
        spe_version=spe_version,
        x_dimension=x_dimension,
        y_dimension=y_dimension,
        frame_count=frame_count,
        data_type_code=data_type_code,
        data_type_name=SPE_DATA_TYPES.get(
            data_type_code,
            "unknown"
        ),
    )
