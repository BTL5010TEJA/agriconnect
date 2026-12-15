"""Transparent daily irrigation water-balance calculations.

This module is deliberately independent of the ML model: an unvalidated model
must not determine application quantities for a real field.
"""

import math
from numbers import Real


def _number(name, value, *, minimum=None, strict_minimum=False):
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if minimum is not None and (value <= minimum if strict_minimum else value < minimum):
        operator = "greater than" if strict_minimum else "at least"
        raise ValueError(f"{name} must be {operator} {minimum}")
    return float(value)


def calculate_irrigation(
    *,
    area_m2,
    et0_mm_day,
    kc,
    kc_source,
    effective_rainfall_mm,
    irrigation_efficiency,
    soil_water_contribution_mm=0,
):
    """Calculate a daily net depth and gross application volume.

    ETc = ET0 * Kc. Net depth subtracts the caller-provided effective rainfall
    and available soil-water contribution. Gross depth accounts for the
    caller-provided application efficiency. No forecast or crop coefficient is
    inferred by this function.
    """
    area = _number("area_m2", area_m2, minimum=0, strict_minimum=True)
    et0 = _number("et0_mm_day", et0_mm_day, minimum=0)
    coefficient = _number("kc", kc, minimum=0, strict_minimum=True)
    rainfall = _number("effective_rainfall_mm", effective_rainfall_mm, minimum=0)
    efficiency = _number(
        "irrigation_efficiency", irrigation_efficiency, minimum=0, strict_minimum=True
    )
    soil_water = _number("soil_water_contribution_mm", soil_water_contribution_mm, minimum=0)

    if efficiency > 1:
        raise ValueError("irrigation_efficiency must be at most 1")
    if not isinstance(kc_source, str) or not kc_source.strip():
        raise ValueError("kc_source must identify the source of the crop coefficient")

    etc = et0 * coefficient
    net_depth = max(0.0, etc - rainfall - soil_water)
    gross_depth = net_depth / efficiency
    volume_m3 = gross_depth * area / 1000.0

    return {
        "status": "baseline_indicates_irrigation" if net_depth > 0 else "baseline_indicates_no_irrigation",
        "method": "daily ET0 x Kc water balance",
        "crop_evapotranspiration_mm_day": round(etc, 3),
        "effective_rainfall_mm": round(rainfall, 3),
        "soil_water_contribution_mm": round(soil_water, 3),
        "net_irrigation_depth_mm": round(net_depth, 3),
        "gross_irrigation_depth_mm": round(gross_depth, 3),
        "field_area_m2": round(area, 3),
        "irrigation_efficiency": round(efficiency, 4),
        "water_volume_m3": round(volume_m3, 3),
        "water_volume_liters": round(volume_m3 * 1000.0, 1),
        "kc_source": kc_source.strip(),
        "assumptions": [
            "ET0, Kc, rainfall, and soil-water contribution refer to the same daily period.",
            "Kc is supplied by the caller and has not been independently validated.",
            "Effective rainfall and irrigation efficiency are supplied inputs, not forecasts or measurements from this application.",
            "This baseline does not select an irrigation time and is not a guaranteed field instruction.",
        ],
    }
