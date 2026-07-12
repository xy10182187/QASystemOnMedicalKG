import tempfile
import unittest
import warnings
from pathlib import Path

from question_classifier import QuestionClassifier


class QuestionClassifierTests(unittest.TestCase):
    def test_load_words_reads_utf8_and_ignores_blank_lines(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "words.txt"
            path.write_text("\u7cd6\u5c3f\u75c5\n\n\u9ad8\u8840\u538b\n", encoding="utf-8")

            self.assertEqual(
                QuestionClassifier.load_words(path),
                ["\u7cd6\u5c3f\u75c5", "\u9ad8\u8840\u538b"],
            )

    def test_initialization_does_not_leak_open_files(self):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ResourceWarning)
            QuestionClassifier()

        self.assertEqual(
            [warning for warning in caught if warning.category is ResourceWarning],
            [],
        )


if __name__ == "__main__":
    unittest.main()