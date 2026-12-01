# TIZIM Schedule

[![Schedule tests](https://github.com/Nagibator9669/tizim-schedule/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Nagibator9669/tizim-schedule/actions/workflows/ci.yml)

A small Python library for recurring deadlines in task-management and messaging bots. It extracts the scheduling rules from TIZIM, a Telegram-based workflow tool, without including the bot, its deployment, or any customer data.

Given a reference time, it computes the next weekly, fixed monthly, or true month-end deadline and returns a stable period key. It also tells the caller when an unresolved occurrence can be automatically closed. **Automatically closed does not mean the work was done.**

## Quick start

Use Python 3.11 or later. The module has no runtime dependencies. From the repository root, run the quick start below in Python, or install it locally with `python -m pip install .`.

To install the tagged release directly from GitHub:

```sh
python -m pip install "https://github.com/Nagibator9669/tizim-schedule/archive/refs/tags/v0.1.0.tar.gz"
```

```python
from datetime import datetime

from tizim_schedule import next_occurrence

# Dates are local to the workspace.
report = next_occurrence(datetime(2028, 2, 10, 9), "month_end")
assert report.deadline == datetime(2028, 2, 29, 18)
assert report.period_key == "2028-02"
assert report.grace_days == 15
assert report.eligible_for_automatic_closure(datetime(2028, 3, 15, 18))
assert not report.eligible_for_automatic_closure(
    datetime(2028, 3, 15, 18), extension_pending=True
)
```

- Weekly: specify an integer from 1 (Monday) to 7 (Sunday). Default: Monday. Three days of grace.
- Fixed monthly: specify a day from 1 to 28. Default: day 1. Fifteen days of grace.
- Month-end: omit `day`. Fifteen days of grace.

Deadlines are at 18:00 local time. Pass a naive datetime after converting the current time to the workspace's timezone. The library does not interpret timezones, change task status, or send reminders. Persist the deadline, period key, and grace period together so changing a series cannot change old occurrences. Use the period key together with your own series ID for deduplication.

## Develop

`python -m unittest discover -s tests -v`

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE). This license applies to this standalone library, not the private TIZIM application or its deployment.
