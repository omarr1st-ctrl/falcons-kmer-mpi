
"""Hand-counted correctness tests for the k-mer counter."""

import unittest
import tempfile
from collections import Counter
from pathlib import Path

from count_kmers import chunks
from src.serial import count
from src.fasta import read_record


class HandCountedExamples(unittest.TestCase):

    def test_window_at_a_partition_boundary(self):
        self.assertEqual(
            count("ACGTAC", 3),
            Counter({"ACG": 1, "CGT": 1, "GTA": 1, "TAC": 1}),
        )

    def test_overlapping_repeats_are_not_lost(self):
        self.assertEqual(count("AAAAA", 3), Counter({"AAA": 3}))

    def test_last_start_position_is_counted(self):
        self.assertEqual(count("ACG", 3), Counter({"ACG": 1}))

    def test_text_shorter_than_k(self):
        self.assertEqual(count("AC", 3), Counter())

    def test_smallest_word_length(self):
        self.assertEqual(count("AACA", 1), Counter({"A": 3, "C": 1}))


class EdgeCases(unittest.TestCase):

    def test_k_larger_than_text(self):
        self.assertEqual(count("AC", 5), Counter())

    def test_k_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            count("ACGT", 0)


class PartitioningTests(unittest.TestCase):

    def test_different_partition_counts_match_full_sequence(self):
        seq = "ACGTAC"
        k = 3
        expected = Counter({
            "ACG": 1,
            "CGT": 1,
            "GTA": 1,
            "TAC": 1,
        })

        for ranks in (2, 3, 4, 5):
            combined = Counter()

            for piece in chunks(seq, k, ranks):
                combined.update(count(piece, k))

            with self.subTest(ranks=ranks):
                self.assertEqual(combined, expected)

    def test_empty_partitions_do_not_lose_kmers(self):
        seq = "ACG"
        k = 3
        pieces = list(chunks(seq, k, 3))

        self.assertEqual(pieces.count(""), 2)

        combined = Counter()
        for piece in pieces:
            combined.update(count(piece, k))

        self.assertEqual(combined, Counter({"ACG": 1}))


class FastaValidationTests(unittest.TestCase):

    def test_multiple_fasta_records_are_rejected(self):
        fasta_content = ">record1\nACGT\n>record2\nTGCA\n"

        with tempfile.TemporaryDirectory() as temp_dir:
            fasta_path = Path(temp_dir) / "multiple.fasta"
            fasta_path.write_text(fasta_content, encoding="utf-8")

            with self.assertRaisesRegex(
                ValueError, "Use a single FASTA record"
            ):
                read_record(fasta_path)


if __name__ == "__main__":
    unittest.main()
