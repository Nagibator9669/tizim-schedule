# Contributing

Run `python -m unittest discover -s tests -v` before submitting a change. For a scheduling bug, include the reference time, cadence, day, expected deadline, and actual deadline. Use synthetic examples with no customer or Telegram data.

Keep the module independent of Telegram, databases, and AI providers. Changes to deadline boundaries or grace periods need a regression test and an explanation of how existing occurrences behave.

Good first contributions include leap-year and year-boundary regression cases, clearer integration examples, and documenting which application states should block automatic closure.
