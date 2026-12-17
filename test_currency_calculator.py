import tempfile
import unittest
from pathlib import Path

import currency_calculator as cc


class LoadRatesTest(unittest.TestCase):
    def test_bundled_file_loads_every_currency(self):
        rates = cc.load_rates()
        self.assertEqual(len(rates), 53)
        self.assertAlmostEqual(rates["US Dollar"], 0.012196)

    def test_romanian_leu_uses_the_inr_rate_not_the_inverse(self):
        # This line used spaces instead of a tab, so the wrong column was read.
        self.assertAlmostEqual(cc.load_rates()["Romanian New Leu"], 0.060469)

    def test_every_rate_matches_its_inverse_column(self):
        lines = cc.DATA_FILE.read_text(encoding="utf-8").splitlines()
        for line in filter(str.strip, lines):
            name, per_inr, inr_per = (f.strip() for f in line.split("\t"))
            with self.subTest(currency=name):
                self.assertAlmostEqual(float(per_inr) * float(inr_per), 1.0, places=2)

    def _load(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rates.txt"
            path.write_text(text, encoding="utf-8")
            return cc.load_rates(path)

    def test_handles_windows_line_endings_spaces_and_blank_lines(self):
        rates = self._load("Euro\t0.5\t2\r\n\r\nYen  1.5  0.6\r\n")
        self.assertEqual(rates, {"Euro": 0.5, "Yen": 1.5})

    def test_rejects_malformed_lines_with_a_clear_message(self):
        with self.assertRaisesRegex(ValueError, "line 1"):
            self._load("Euro\n")
        with self.assertRaisesRegex(ValueError, "positive"):
            self._load("Euro\t0\t0\n")


class HelpersTest(unittest.TestCase):
    def test_find_currency_ignores_case_and_spaces(self):
        rates = {"US Dollar": 0.012}
        self.assertEqual(cc.find_currency(rates, "  us dollar "), "US Dollar")
        self.assertIsNone(cc.find_currency(rates, "Dollar"))

    def test_parse_amount(self):
        self.assertEqual(cc.parse_amount("1500"), 1500.0)
        self.assertEqual(cc.parse_amount("1,500.50"), 1500.5)
        self.assertEqual(cc.parse_amount("0"), 0.0)
        for bad in ["", "abc", "-5", "nan", "inf"]:
            with self.subTest(value=bad):
                self.assertIsNone(cc.parse_amount(bad))

    def test_convert(self):
        self.assertAlmostEqual(cc.convert(1000, 0.012196), 12.196)


class MainTest(unittest.TestCase):
    def run_main(self, answers):
        output = []
        result = cc.main(input_fn=lambda _prompt: answers.pop(0), output_fn=output.append,
                         rates={"US Dollar": 0.012196, "Euro": 0.012229})
        return result, "\n".join(output)

    def test_happy_path_prints_a_formatted_result(self):
        result, out = self.run_main(["1000", "us dollar"])
        self.assertAlmostEqual(result, 12.196)
        self.assertIn("1,000.00 INR = 12.20 US Dollar", out)

    def test_reprompts_on_bad_amount_and_unknown_currency(self):
        result, out = self.run_main(["abc", "-1", "250", "Pound", "Euro"])
        self.assertAlmostEqual(result, 250 * 0.012229)
        self.assertEqual(out.count("Please enter a non-negative number"), 2)
        self.assertIn("Not in the list", out)


if __name__ == "__main__":
    unittest.main()
