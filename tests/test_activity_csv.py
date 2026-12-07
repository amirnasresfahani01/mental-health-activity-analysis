import io
from pathlib import Path
import tempfile
import unittest
from src.activity_csv import CSVValidationError, summarize_csv, summarize_csv_file
from src.activity_summary import ActivitySummary

HEADER = 'timestamp,date,activity\n'

def row(timestamp='2026-01-01 00:00:00', date='2026-01-01', activity='0'):
    return f'{timestamp},{date},{activity}\n'

class ActivityCSVTests(unittest.TestCase):
    def parse(self, body):
        return summarize_csv(io.StringIO(HEADER + body))

    def test_summary_and_zero(self):
        result = self.parse(row() + row('2026-01-01 00:01:00', activity='8'))
        self.assertEqual(result.activity, ActivitySummary(2, 8, 0, 8, 4.0, 1))
        self.assertEqual((result.gap_count, result.missing_minute_slots), (0, 0))

    def test_gaps_across_midnight(self):
        result = self.parse(row('2026-01-01 23:59:00') + row('2026-01-02 00:03:00', '2026-01-02', '9'))
        self.assertEqual((result.gap_count, result.missing_minute_slots), (1, 3))
        self.assertEqual(result.activity.count, 2)

    def test_multiple_gaps(self):
        result = self.parse(row() + row('2026-01-01 00:02:00') + row('2026-01-01 00:06:00'))
        self.assertEqual((result.gap_count, result.missing_minute_slots), (2, 4))

    def test_duplicate_rejected(self):
        with self.assertRaisesRegex(CSVValidationError, 'duplicate'):
            self.parse(row() + row())

    def test_out_of_order_rejected(self):
        with self.assertRaisesRegex(CSVValidationError, 'non-increasing'):
            self.parse(row('2026-01-01 00:01:00') + row())

    def test_bad_values_rejected(self):
        for value in ('', '-1', '1.5', 'NaN', ' 1', 'True', '1e3'):
            with self.subTest(value=value), self.assertRaises(CSVValidationError):
                self.parse(row(activity=value))

    def test_bad_timestamps_rejected(self):
        for value in ('', '2026-02-30 00:00:00', '2026-01-01T00:00:00', '2026-01-01 00:00:01', '2026-01-01 00:00:00Z'):
            with self.subTest(value=value), self.assertRaises(CSVValidationError):
                self.parse(row(timestamp=value))

    def test_date_mismatch(self):
        with self.assertRaises(CSVValidationError):
            self.parse(row(date='2026-01-02'))

    def test_bad_headers(self):
        for header in ('', 'date,timestamp,activity\n', 'timestamp,date,activity,extra\n'):
            with self.subTest(header=header), self.assertRaises(CSVValidationError):
                summarize_csv(io.StringIO(header))

    def test_empty_recording(self):
        with self.assertRaises(CSVValidationError):
            self.parse('')

    def test_bad_row_width_and_quotes(self):
        for body in ('\n', 'a,b\n', 'a,b,c,d\n', '"unterminated\n'):
            with self.subTest(body=body), self.assertRaises(CSVValidationError):
                self.parse(body)

    def test_utf8_bom_and_crlf(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'synthetic.csv'
            p.write_bytes(('\ufeff' + HEADER + row()).replace('\n','\r\n').encode('utf-8'))
            self.assertEqual(summarize_csv_file(p).activity.count, 1)

    def test_invalid_utf8(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'synthetic.csv'
            p.write_bytes(b'\xff')
            with self.assertRaises(CSVValidationError):
                summarize_csv_file(p)
