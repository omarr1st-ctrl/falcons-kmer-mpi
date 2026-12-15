
"""Hand-counted correctness tests for the k-mer counter."""

import unittest
from collections import Counter

from count_kmers import chunks
from src.serial import count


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
        examples = {
            "ACGTAC": Counter({"ACG": 1, "CGT": 1, "GTA": 1, "TAC": 1}),
            "AAAAA": Counter({"AAA": 3}),
        }
        for seq, expected in examples.items():
            for ranks in range(1, 8):
                with self.subTest(seq=seq, ranks=ranks):
                    combined = Counter()
                    for piece in chunks(seq, 3, ranks):
                        combined.update(count(piece, 3))
                    self.assertEqual(combined, expected)

    def test_empty_partitions_do_not_lose_kmers(self):
        seq = "ACG"
        k = 3
        pieces = list(chunks(seq, k, 3))

        self.assertEqual(pieces, ["", "", "ACG"])

        combined = Counter()
        for piece in pieces:
            combined.update(count(piece, k))

        self.assertEqual(combined, Counter({"ACG": 1}))


if __name__ == "__main__":
    unittest.main()
