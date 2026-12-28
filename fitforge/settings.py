"""Enclosure settings schema for cad/<config>.enclosure.yaml files."""

import math
from dataclasses import dataclass, fields
from typing import Any

import yaml

FASTENING_TYPES = ("screw", "snap")


def _as_number(name: str, value: Any) -> float:
    # bool is a subclass of int, so it must be rejected explicitly.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number, got {value!r}")
    try:
        number = float(value)
    except OverflowError:
        raise ValueError(f"{name} must be a finite number, got {value!r}") from None
    if not math.isfinite(number):
        raise ValueError(f"{name} must be a finite number, got {value!r}")
    return number


@dataclass
class EnclosureSettings:
    wall_thickness_mm: float = 2.0
    clearance_mm: float = 1.5
    material: str = "PLA"
    smoothing_factor: float = 0.5
    fastening_type: str = "screw"
    printer_bed_size_mm: float = 220.0

    def __post_init__(self) -> None:
        self.wall_thickness_mm = _as_number("wall_thickness_mm", self.wall_thickness_mm)
        self.clearance_mm = _as_number("clearance_mm", self.clearance_mm)
        self.smoothing_factor = _as_number("smoothing_factor", self.smoothing_factor)
        self.printer_bed_size_mm = _as_number("printer_bed_size_mm", self.printer_bed_size_mm)

        if not isinstance(self.material, str):
            raise ValueError(f"material must be a string, got {self.material!r}")
        if self.fastening_type not in FASTENING_TYPES:
            raise ValueError(
                f"fastening_type must be one of {list(FASTENING_TYPES)}, "
                f"got {self.fastening_type!r}"
            )
        if self.wall_thickness_mm <= 0:
            raise ValueError(f"wall_thickness_mm must be > 0, got {self.wall_thickness_mm}")
        if self.clearance_mm < 0:
            raise ValueError(f"clearance_mm must be >= 0, got {self.clearance_mm}")
        if not 0 <= self.smoothing_factor <= 1:
            raise ValueError(f"smoothing_factor must be in [0, 1], got {self.smoothing_factor}")
        if self.printer_bed_size_mm <= 0:
            raise ValueError(f"printer_bed_size_mm must be > 0, got {self.printer_bed_size_mm}")


def load(path: str) -> EnclosureSettings:
    """Read and validate an enclosure settings YAML file.

    An empty file yields all defaults. Missing keys take their defaults.
    Unknown keys and non-mapping top-level values raise ValueError.
    """
    with open(path, "r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)

    if data is None:
        return EnclosureSettings()
    if not isinstance(data, dict):
        raise ValueError(
            f"{path}: top-level YAML value must be a mapping, got {type(data).__name__}"
        )

    known = {f.name for f in fields(EnclosureSettings)}
    unknown = sorted(str(key) for key in data if key not in known)
    if unknown:
        raise ValueError(f"{path}: unknown keys: {', '.join(unknown)}")

    return EnclosureSettings(**data)
