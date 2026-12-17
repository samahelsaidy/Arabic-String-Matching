"""Every matcher, on bytes and on code points, against the independent oracle."""
import random
import unittest

from src.algorithms.kmp import failure_function
from src.algorithms.bmh import shift_table
from src.benchmarks.instances import make_patterns
from src.matching import ALGORITHMS, byte_matching, unicode_matching
from src.utils.corpus import clean_gutenberg, clean_openiti
from src.utils.oracle import oracle

CASES = [
    ("", ["a"]), ("abc", [""]), ("", [""]), ("ab", ["abc"]), ("aaaaa", ["aa"]),
    ("abababab", ["abab", "ab", "b"]), ("hello world", ["xyz"]), ("ushers", ["he", "she", "his", "hers"]),
    ("مدرسة المدرسة", ["مدرسة", "در", "ة"]), ("مَدْرَسَة مدرسة", ["مدرسة", "مَدْرَسَة"]),
    ("أحمد إحمد احمد آحمد", ["أحمد", "احمد"]), ("Python بايثون 3.11 لغة", ["ن 3", "Python بايثون"]),
    ("a€b😀c€😀", ["€", "😀", "€😀"]), ("a\x00b\x00", ["\x00b"]), ("abcabc", ["abc", "abc"]),
    ("ممممم", ["مم", "ممم"]),
]


class TestAlgorithms(unittest.TestCase):
    def check(self, text, patterns):
        data, raw = text.encode("utf-8"), [p.encode("utf-8") for p in patterns]
        chars, octets = oracle(text, patterns), oracle(data, raw)
        offsets = byte_matching.byte_to_codepoint_offsets(data)
        self.assertEqual(sorted((offsets[i], p) for i, p in octets), chars, "byte/code-point disagreement")
        for name in ALGORITHMS:
            with self.subTest(algorithm=name, text=text[:40], patterns=patterns[:4]):
                self.assertEqual(unicode_matching.find_all(text, patterns, name), chars)
                self.assertEqual(byte_matching.find_all(text, patterns, name), octets)
                if name in ("naive", "kmp", "bmh", "ac"):
                    ints = ALGORITHMS[name]([list(map(ord, p)) for p in patterns])
                    self.assertEqual(sorted(ints.search(list(map(ord, text)))), chars)

    def test_fixed_cases(self):
        for text, patterns in CASES:
            self.check(text, patterns)

    def test_oracle_against_known_answer(self):
        self.assertEqual(oracle("aaaa", ["aa"]), [(0, 0), (1, 0), (2, 0)])
        self.assertEqual(oracle("ushers", ["he", "she", "hers"]), [(1, 1), (2, 0), (2, 2)])

    def test_random_cases(self):
        rng = random.Random(7)
        for alphabet in ("ab", "abc ", "ابت ", "ab€😀", "aا b"):
            for _ in range(300):
                text = "".join(rng.choices(alphabet, k=rng.randint(0, 60)))
                patterns = ["".join(rng.choices(alphabet, k=rng.randint(0, 6))) for _ in range(rng.randint(1, 8))]
                self.check(text, patterns)

    def test_positions_differ_between_representations(self):
        self.assertEqual(unicode_matching.find_all("اب ab", ["ab"]), [(3, 0)])
        self.assertEqual(byte_matching.find_all("اب ab", ["ab"]), [(5, 0)])

    def test_malformed_utf8_rejected(self):
        for bad in (b"\xc3", b"\x80", b"\xc0\xaf", b"\xed\xa0\x80"):
            with self.assertRaises(UnicodeDecodeError):
                unicode_matching.find_all(bad, ["a"])

    def test_preprocessing(self):
        self.assertEqual(failure_function("aaa"), [-1, -1, -1, 2])
        self.assertEqual(shift_table("abc"), {"a": 2, "b": 1})

    def test_pattern_generation(self):
        text = "كتب الولد الدرس ثم قرأ الولد الكتاب " * 5
        for density in ("present", "absent", "frequent"):
            found = make_patterns(text, 4, 2, density, random.Random(1))
            self.assertEqual(len(set(found)), 2)
            self.assertEqual(all(p in text for p in found), density != "absent")

    def test_cleaning(self):
        self.assertEqual(clean_openiti("x\n#META#Header#End#\n# قال PageV01P002 ms12\n~~ الله"), "قال الله")
        self.assertEqual(clean_gutenberg("h *** START OF X *** body  text *** END OF X ***"), "body text")


if __name__ == "__main__":
    unittest.main()
