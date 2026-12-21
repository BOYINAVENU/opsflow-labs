import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from feed_diff import compare, load_prices, main


class FeedTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.csv"
        self.examples = Path(__file__).parent / "examples"

    def parse(self, data):
        self.path.write_text(data, encoding="utf-8")
        return load_prices(self.path)

    def test_exact_decimals_and_id_preservation(self):
        a = self.parse("id,price\n001,10.000 USD\n1,10.000000000000001 USD\n")
        b = self.parse("id,price,currency\n1,10,usd\n001,10,USD\n")
        self.assertEqual([x["id"] for x in compare(a, b)["issues"]], ["1"])

    def test_unicode_bom_and_quoted_csv(self):
        prices = self.parse('\ufeffPrice,ID,title\n100 INR,"नमस्ते,1","a,b"\n')
        self.assertIn("नमस्ते,1", prices)

    def test_all_finding_types_and_json_exit(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = main([str(self.examples / name) for name in ("feed.csv", "store.csv")] + ["--json"])
        self.assertEqual(code, 1)
        report = json.loads(out.getvalue())
        self.assertEqual((report["checked"], report["matched"]), (5, 1))
        self.assertEqual([i["issue"] for i in report["issues"]], [
            "missing_from_store", "currency_mismatch", "price_mismatch", "missing_from_feed"])
        self.assertEqual(report["issues"][2]["store"], "39.00 USD")

    def test_clean_exit(self):
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main([str(self.examples / "store.csv")] * 2), 0)
        self.assertIn("4 of 4", output.getvalue())

    def test_reject_ambiguous_ids(self):
        for rows in [" ,9 USD", "M,10 USD\n M ,12 USD"]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.parse("id,price\n" + rows)

    def test_reject_bad_values(self):
        for price in ["-1 USD", "NaN USD", "1e2 GBP", "1.2.3 EUR", "30", "", "4 $", "1 EUR USD"]:
            with self.subTest(price=price), self.assertRaises(ValueError):
                self.parse("id,price\nA," + price)

    def test_reject_conflicting_currency(self):
        with self.assertRaisesRegex(ValueError, "conflicting"):
            self.parse("id,price,currency\nA,3 USD,EUR\n")

    def test_bad_structure(self):
        for data in ["", "id,price\n", "id,cost\nA,3 USD", "id,ID,price\nA,B,2 USD",
                     "id,price\nA,3 USD,B", "id,price\nA", 'id,price\nA,"2 USD']:
            with self.subTest(data=data), self.assertRaises((ValueError, csv.Error)):
                self.parse(data)

    def test_input_error_exit_and_no_partial_report(self):
        self.path.write_text("id,price\nA,10 USD\nB,invalid", encoding="utf-8")
        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()) as out:
            with self.assertRaises(SystemExit) as error:
                main([str(self.path)] * 2)
        self.assertEqual(error.exception.code, 2)
        self.assertEqual(out.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
