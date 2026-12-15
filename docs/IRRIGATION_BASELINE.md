# Irrigation baseline API

The Flask application exposes an authenticated endpoint at `POST /api/v1/irrigation/recommendations`. It calculates a transparent daily water balance; it does not call an ML model, fetch weather, or invent crop parameters.

## Request

Send JSON with area in square metres, ET0 in mm/day, a crop coefficient and its source, effective rainfall in mm for the same period, and irrigation efficiency as a fraction from greater than zero through 1. `soil_water_contribution_mm` is optional and defaults to zero.

```json
{
  "area_m2": 10000,
  "et0_mm_day": 5,
  "kc": 1.1,
  "kc_source": "Reviewed source or advisor reference",
  "effective_rainfall_mm": 1,
  "irrigation_efficiency": 0.8,
  "soil_water_contribution_mm": 0
}
```

## Calculation

- Crop evapotranspiration: `ETc = ET0 × Kc`.
- Net depth: `max(0, ETc − effective rainfall − soil-water contribution)`.
- Gross application depth: `net depth / irrigation efficiency`.
- Volume: `gross depth (mm) × field area (m²) / 1000` to produce cubic metres; litres are cubic metres × 1000.

A hectare receiving a 10 mm gross depth corresponds to 100 m³ before any further operational constraints. The endpoint reports a baseline status, not an irrigation time or guaranteed instruction.

## Safety and current limitations

- Kc, ET0, effective rainfall, soil-water contribution, and efficiency are caller-provided. The application does not currently verify their source or connect to a weather provider.
- The crop coefficient source is required and echoed in the response, but values still need review by a qualified agronomist for the crop, variety, and growth stage.
- The calculation is a simple daily balance; it does not model root-zone depletion, forecast uncertainty, salinity, water restrictions, or field-specific application constraints.
- Missing soil-water information defaults to zero contribution and is disclosed in the response assumptions. Use measured or qualified-advisor inputs before making field decisions.
- The existing 30-day scheduler and synthetic-label crop classifier are prototype functionality, not validated agronomic decision systems. No ML irrigation prediction is used by this endpoint.

## Local verification

Run the dependency-free calculation tests with:

```bash
python -m unittest -v test_irrigation_engine.py
```
