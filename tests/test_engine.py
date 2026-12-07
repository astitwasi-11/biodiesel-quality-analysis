import math
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.engine import Inputs, calculate

class CalculationTests(unittest.TestCase):
    def test_sample_stoichiometry_and_closure(self):
        r=calculate(Inputs())
        self.assertAlmostEqual(r["oil_mass_kg"], 0.455, places=9)
        self.assertAlmostEqual(r["theoretical_biodiesel_kg"], 0.4571, delta=0.001)
        self.assertGreater(r["estimated_biodiesel_kg"], 0)
        self.assertAlmostEqual(r["mass_balance_closure_pct"], 100, delta=0.002)
        self.assertEqual(r["limiting_reactant"], "Oil")

    def test_mass_input_conversion(self):
        r=calculate(Inputs(oil_amount=1, oil_unit="kg", methanol_ml=0,
                           conversion_pct=None))
        self.assertEqual(r["oil_mass_kg"], 1)
        self.assertEqual(r["theoretical_conversion_cap_pct"], 0)
        self.assertIsNone(r["estimated_biodiesel_kg"])

    def test_no_invented_conversion(self):
        r=calculate(Inputs(conversion_pct=None))
        self.assertIsNone(r["estimated_biodiesel_kg"])
        self.assertIsNone(r["mass_balance_closure_pct"])
        self.assertGreater(r["theoretical_biodiesel_kg"], 0)

    def test_limited_methanol_caps_conversion_and_closes_balance(self):
        r=calculate(Inputs(methanol_ml=1, conversion_pct=100))
        self.assertEqual(r["limiting_reactant"], "Methanol")
        self.assertLess(r["estimated_conversion_pct"], 100)
        self.assertAlmostEqual(r["mass_balance_closure_pct"], 100, delta=0.002)

    def test_invalid_units_and_ranges(self):
        with self.assertRaises(ValueError): calculate(Inputs(oil_unit="gallon"))
        with self.assertRaises(ValueError): calculate(Inputs(methanol_purity=101))
        with self.assertRaises(ValueError): calculate(Inputs(oil_amount=0))

if __name__=="__main__": unittest.main()
