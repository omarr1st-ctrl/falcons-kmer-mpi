"""Tests for the FASTA reader and input validation in src/fasta.py."""

import gzip
from pathlib import Path
import tempfile
import unittest

from count_kmers import read_record as checkpoint_read_record
from src.fasta import read_record

ROOT = Path(__file__).resolve().parent.parent


class FastaReaderTests(unittest.TestCase):

    def test_team_example_returns_exact_uppercase_sequence(self):
        seq = read_record(ROOT / "data" / "example.fasta")
        self.assertEqual(seq, "ACGTAC")

    def test_gzip_and_plain_fasta_match(self):
        content = ">sample\nacgt\nTGca\n"
        with tempfile.TemporaryDirectory() as tmp:
            plain = Path(tmp) / "sample.fasta"
            compressed = Path(tmp) / "sample.fasta.gz"
            plain.write_text(content, encoding="utf-8")
            with gzip.open(compressed, "wt", encoding="utf-8") as handle:
                handle.write(content)
            self.assertEqual(read_record(plain), "ACGTTGCA")
            self.assertEqual(read_record(compressed), read_record(plain))

    def test_k12_reference_length_and_parity_with_checkpoint(self):
        k12 = ROOT / "k12.fna.gz"
        seq = read_record(k12)
        self.assertEqual(len(seq), 4_641_652)
        self.assertEqual(set(seq), {"A", "C", "G", "T"})
        self.assertEqual(seq, checkpoint_read_record(k12))

    def test_missing_header_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "no_header.fasta"
            bad.write_text("ACGT\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "header"):
                read_record(bad)

    def test_second_header_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "multi.fasta"
            bad.write_text(">first\nACGT\n>second\nTGCA\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "single FASTA record"):
                read_record(bad)

    def test_non_acgt_base_is_rejected_with_cause(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "ambiguous.fasta"
            bad.write_text(">ambiguous\nACGTN\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "N"):
                read_record(bad)


if __name__ == "__main__":
    unittest.main()
