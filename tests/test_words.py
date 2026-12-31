"""Day 09, C09.2: the words of the summary and its two functions."""

import importlib
import unittest


class WordsTest(unittest.TestCase):
    def test_money(self):
        words = importlib.import_module("app.words")
        cases = [
            ("123456.7800", "123,456.78"),
            ("-55.81", "-55.81"),
            ("793.125", "793.13"),
            (0, "0.00"),
            ("-0.004", "0.00"),
        ]
        for value, shown in cases:
            with self.subTest(value=value):
                self.assertEqual(words.money(value), shown)
        for value in ("abc", "nan", "inf"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                words.money(value)

    def test_chance(self):
        words = importlib.import_module("app.words")
        cases = [
            (0.012345678, "1.2%"),
            (0.05, "5.0%"),
            (0.00062, "0.062%"),
            (1.0, "100%"),
            (0.0, "0%"),
            (0.0996, "10%"),
            ("0.0123", "1.2%"),
        ]
        for value, shown in cases:
            with self.subTest(value=value):
                self.assertEqual(words.chance(value), shown)
        for value in ("abc", "nan", "inf", float("nan")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                words.chance(value)
