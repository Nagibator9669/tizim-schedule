from datetime import datetime, timedelta, timezone
import unittest

from tizim_schedule import next_occurrence


class ScheduleTests(unittest.TestCase):
    def test_weekly_uses_iso_year_and_week(self):
        actual = next_occurrence(datetime(2024, 12, 29, 19), "weekly", day=1)
        self.assertEqual(actual.deadline, datetime(2024, 12, 30, 18))
        self.assertEqual(actual.period_key, "2025-W01")
        self.assertEqual(actual.grace_days, 3)

    def test_next_occurrence_is_strictly_later_than_now(self):
        now = datetime(2026, 11, 30, 18)
        self.assertEqual(next_occurrence(now, "weekly", day=1).deadline, datetime(2026, 12, 7, 18))
        self.assertEqual(next_occurrence(now, "month_end").deadline, datetime(2026, 12, 31, 18))
        self.assertEqual(next_occurrence(now - timedelta(seconds=1), "month_end").deadline, now)

    def test_month_end_tracks_the_actual_last_day(self):
        for year, day in ((2027, 28), (2028, 29)):
            with self.subTest(year=year):
                actual = next_occurrence(datetime(year, 2, 2), "month_end")
                self.assertEqual(actual.deadline, datetime(year, 2, day, 18))
                self.assertEqual(actual.period_key, f"{year}-02")
                self.assertEqual(actual.grace_days, 15)

    def test_fixed_monthly_day_rolls_over_the_year(self):
        actual = next_occurrence(datetime(2026, 12, 25), "monthly", day=25)
        self.assertEqual(actual.deadline, datetime(2026, 12, 25, 18))
        actual = next_occurrence(actual.deadline, "monthly", day=25)
        self.assertEqual(actual.deadline, datetime(2027, 1, 25, 18))

    def test_auto_closure_cutoff_and_exceptions(self):
        for cadence, days in (("weekly", 3), ("monthly", 15), ("month_end", 15)):
            with self.subTest(cadence=cadence):
                occurrence = next_occurrence(datetime(2026, 11, 18), cadence)
                cutoff = occurrence.deadline + timedelta(days=days)
                self.assertFalse(occurrence.eligible_for_automatic_closure(cutoff - timedelta(microseconds=1)))
                self.assertTrue(occurrence.eligible_for_automatic_closure(cutoff))
                self.assertFalse(occurrence.eligible_for_automatic_closure(cutoff, awaiting_review=True))
                self.assertFalse(occurrence.eligible_for_automatic_closure(cutoff, extension_pending=True))
                self.assertFalse(occurrence.eligible_for_automatic_closure(cutoff, pending=False))

    def test_old_occurrence_keeps_its_original_grace_period(self):
        now = datetime(2026, 11, 25)
        old = next_occurrence(now, "month_end")
        new = next_occurrence(now, "weekly")
        self.assertEqual((old.grace_days, new.grace_days), (15, 3))

    def test_invalid_schedule_is_rejected(self):
        now = datetime(2026, 1, 1)
        for cadence, day in (("daily", None), ("monthly", 29), ("monthly", 0),
                             ("weekly", 8), ("weekly", True), ("weekly", 2.5), ("month_end", 1)):
            with self.subTest(cadence=cadence, day=day), self.assertRaises(ValueError):
                next_occurrence(now, cadence, day=day)
        with self.assertRaises(ValueError):
            next_occurrence(now.replace(tzinfo=timezone.utc), "month_end")


if __name__ == "__main__":
    unittest.main()
