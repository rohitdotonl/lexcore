"""Native messaging validates selections and exposes only local definitions."""
from unittest import TestCase
from unittest.mock import patch
from clients.chromium import host


class SelectionHostTests(TestCase):
    def test_mismatch_and_missing_offsets_rejected_before_lookup(self):
        with patch.object(host, "LexCore") as reader:
            for span in ([0, 4], None, [True, 5], [-4, 9]):
                with self.assertRaises(ValueError):
                    host.lookup(dict(query="bank", context="the bank", span=span))
            reader.assert_not_called()

    def test_pass_exact_span_and_limit_fields(self):
        with patch.object(host, "LexCore") as reader:
            lookup = reader.return_value.__enter__.return_value.lookup
            lookup.return_value = dict(groups=[dict(senses=[dict(definition="shore", examples=["test"])])])
            result = host.lookup(dict(query="bank", context="the bank", span=[4, 8], action="save"))
            lookup.assert_called_once_with("bank", context="the bank", span=[4, 8], limit=3, example_limit=0)
            self.assertEqual(result, {"meanings": ["shore"]})
