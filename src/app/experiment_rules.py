import re
from pathlib import Path


DAC7_PRESSURES = {
    "P1": 0.99,
    "P2": 3.16,
    "P3": 20.02,
    "P4": 24.76,
    "P5": 27.99,
    "P6": 30.78,
    "P7": 38.40,
    "P8": 40.10,
    "P9": 43.40,
    "P10": 45.40,
    "P11": 49.30,
    "P12": 54.10,
    "P13": 58.20,
    "P14": 63.00,
    "P15": 55.09,
    "P16": 57.05,
    "P17": 59.34,
}


DAC10_PRESSURES = {
    "P1": 0.94,
    "P2": 5.87,
    "P3": 12.50,
    "P4": 16.95,
    "P5": 22.52,
    "P6": 27.27,
    "P7": 33.05,
    "P8": 36.49,
    "P9": 40.16,
    "P10": 42.12,
    "P11": 44.17,
    "P12": 46.26,
    "P13": 48.98,
    "P14": 53.25,
}


def get_dac_number(filename):

    name = Path(filename).name

    match = re.search(
        r"DAC(\d+)",
        name,
        re.IGNORECASE
    )

    if match:
        return int(match.group(1))

    return None


def get_pressure_point(filename):

    name = Path(filename).name

    match = re.search(
        r"(?:^|_)P(\d+)(?:_|\.|$)",
        name,
        re.IGNORECASE
    )

    if match:
        number = int(match.group(1))
        return f"P{number}"

    return None


def get_run_number(filename):

    stem = Path(filename).stem

    match = re.search(
        r"_(\d+)$",
        stem
    )

    if match:
        return int(match.group(1))

    return -1

def is_sample_file(filename):

    name = Path(filename).name.lower()

    if "sample" not in name:
        return False

    if "ruby" in name:
        return False

    return True


def is_piston_file(filename):

    name = Path(filename).name.lower()

    return "piston" in name


def get_pressure_gpa(filename):

    dac_number = get_dac_number(
        filename
    )

    pressure_point = get_pressure_point(
        filename
    )

    if dac_number == 7:
        return DAC7_PRESSURES.get(
            pressure_point
        )

    if dac_number == 10:
        return DAC10_PRESSURES.get(
            pressure_point
        )

    return None


def select_best_files(filepaths):

    sample_files = []

    for filepath in filepaths:

        if is_sample_file(filepath):
            sample_files.append(filepath)

    grouped_files = {}

    for filepath in sample_files:

        dac_number = get_dac_number(
            filepath
        )

        pressure_point = get_pressure_point(
            filepath
        )

        key = (
            dac_number,
            pressure_point
        )

        if key not in grouped_files:
            grouped_files[key] = []

        grouped_files[key].append(
            filepath
        )

    selected_files = []

    for key, candidates in grouped_files.items():

        piston_candidates = [
            filepath
            for filepath in candidates
            if is_piston_file(filepath)
        ]

        if piston_candidates:
            candidates = piston_candidates

        newest_file = max(
            candidates,
            key=get_run_number
        )

        selected_files.append(
            newest_file
        )

    def sorting_key(filepath):

        dac_number = get_dac_number(
            filepath
        )

        pressure = get_pressure_gpa(
            filepath
        )

        if dac_number is None:
            dac_number = 999

        if pressure is None:
            pressure = 999999

        return (
            dac_number,
            pressure
        )

    selected_files.sort(
        key=sorting_key
    )

    return selected_files
