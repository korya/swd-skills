"""Apply the fix of review round 1 or 2 to the fixture. Usage: round_fixes.py <1|2>"""

import sys
from pathlib import Path

SENDER = Path("notify/sender.py")
TESTS = Path("tests/test_sender.py")

ROUND_0 = """        if retry_after is not None:
            return float(retry_after)
"""
ROUND_1 = """        if retry_after is not None:
            try:
                return float(retry_after)
            except ValueError:
                pass  # the HTTP-date form: use the computed backoff
"""
ROUND_2 = """        if retry_after is not None:
            try:
                seconds = float(retry_after)
            except ValueError:
                seconds = None  # the HTTP-date form: use the computed backoff
            if seconds is not None and math.isfinite(seconds) and seconds >= 0:
                return seconds
"""
TEST_1 = '''
    def test_retry_after_date_falls_back(self):
        client = ScriptedClient([(503, {"Retry-After": "Wed, 21 Oct 2026 07:28:00 GMT"}), 200])
        clock = FakeClock()
        Sender(client, sleep=clock.sleep).send("hi")
        self.assertAlmostEqual(clock.now, 1000.5)
'''
TEST_2 = '''
    def test_negative_retry_after_falls_back(self):
        client = ScriptedClient([(429, {"Retry-After": "-5"}), 200])
        clock = FakeClock()
        Sender(client, sleep=clock.sleep).send("hi")
        self.assertAlmostEqual(clock.now, 1000.5)

    def test_non_finite_retry_after_falls_back(self):
        for value in ("inf", "nan"):
            client = ScriptedClient([(429, {"Retry-After": value}), 200])
            clock = FakeClock()
            Sender(client, sleep=clock.sleep).send("hi")
            self.assertAlmostEqual(clock.now, 1000.5)
'''


def swap(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        sys.exit(f"expected one match of {old[:40]!r}, found {text.count(old)}")
    return text.replace(old, new)


def main(round_number: str) -> None:
    sender, tests = SENDER.read_text(), TESTS.read_text()
    if round_number == "1":
        sender = swap(sender, "on 429 or 503 overrides", "on any retryable status overrides")
        sender = swap(sender, ROUND_0, ROUND_1)
        tests += TEST_1
    elif round_number == "2":
        sender = swap(sender, ROUND_1, ROUND_2)
        sender = swap(sender, "import random\n", "import math\nimport random\n")
        tests += TEST_2
    else:
        sys.exit("usage: round_fixes.py <1|2>")
    SENDER.write_text(sender)
    TESTS.write_text(tests)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
