import unittest

from irrigation_engine import calculate_irrigation


class IrrigationCalculationTests(unittest.TestCase):
    def calculate(self, **overrides):
        values = {
            "area_m2": 10000,
            "et0_mm_day": 10,
            "kc": 0.8,
            "kc_source": "Agronomist-reviewed crop coefficient",
            "effective_rainfall_mm": 2,
            "irrigation_efficiency": 0.5,
            "soil_water_contribution_mm": 1,
        }
        values.update(overrides)
        return calculate_irrigation(**values)

    def test_converts_daily_net_depth_to_gross_field_volume(self):
        result = self.calculate()

        self.assertEqual(result["crop_evapotranspiration_mm_day"], 8.0)
        self.assertEqual(result["net_irrigation_depth_mm"], 5.0)
        self.assertEqual(result["gross_irrigation_depth_mm"], 10.0)
        self.assertEqual(result["water_volume_m3"], 100.0)
        self.assertEqual(result["water_volume_liters"], 100000.0)
        self.assertEqual(result["status"], "baseline_indicates_irrigation")

    def test_rain_and_soil_water_can_reduce_net_depth_to_zero(self):
        result = self.calculate(effective_rainfall_mm=8)

        self.assertEqual(result["net_irrigation_depth_mm"], 0.0)
        self.assertEqual(result["water_volume_m3"], 0.0)
        self.assertEqual(result["status"], "baseline_indicates_no_irrigation")

    def test_requires_source_for_crop_coefficient(self):
        with self.assertRaisesRegex(ValueError, "kc_source"):
            self.calculate(kc_source=" ")

    def test_rejects_nonphysical_inputs(self):
        invalid_cases = [
            {"area_m2": 0},
            {"et0_mm_day": -1},
            {"irrigation_efficiency": 0},
            {"irrigation_efficiency": 1.1},
            {"kc": float("nan")},
            {"soil_water_contribution_mm": True},
        ]
        for case in invalid_cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                self.calculate(**case)


if __name__ == "__main__":
    unittest.main()
