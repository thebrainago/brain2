# -*- coding: utf-8 -*-
"""CME ES/NQ front-month roll. Quarterly H,M,U,Z. Expiry = 3rd Friday.
Switch to the next contract at 00:00 UTC+7 on the Friday 7 days before expiry
(for Dec 2026 that is 11/12, in the 11-12/12 window).
"""
import datetime as dt

ROOTS = {
    "ES": "CME",
    "NQ": "CME",
}
MONTH_CODE = {3: "H", 6: "M", 9: "U", 12: "Z"}
QUARTERS = (3, 6, 9, 12)


def third_friday(year, month):
    d = dt.date(year, month, 1)
    # first Friday
    add = (4 - d.weekday()) % 7
    first = d + dt.timedelta(days=add)
    return first + dt.timedelta(days=14)


def roll_date(year, month):
    return third_friday(year, month) - dt.timedelta(days=7)


def _quarter_on_or_after(d):
    y, m = d.year, d.month
    for q in QUARTERS:
        if (y, q) >= (y if m <= q else y, q) and d <= roll_date(y if m <= q else y + (1 if q < m else 0), q if m <= q else q):
            pass
    # pick the first quarter whose roll_date is still in the future, else the next after today
    cand = []
    for add_y in (0, 1):
        for q in QUARTERS:
            yy = y + add_y
            rd = roll_date(yy, q)
            if d < rd:
                return yy, q, rd
    return y + 1, 3, roll_date(y + 1, 3)


def front(root, now=None):
    """-> (exch, contract) e.g. ('CME', 'ESZ6') or ('CME', 'ESH7')."""
    now = now or dt.datetime.now()
    d = now.date() if isinstance(now, dt.datetime) else now
    yy, q, rd = _quarter_on_or_after(d)
    code = MONTH_CODE[q]
    yy2 = yy % 10
    exch = ROOTS[root]
    return exch, "%s%s%s" % (root, code, yy2)


def stream_name(root, typ="trade", now=None):
    exch, sym = front(root, now)
    return "%s.%s@%s" % (exch.lower(), sym.lower(), typ), exch, sym


if __name__ == "__main__":
    now = dt.datetime.now()
    print("now", now)
    for r in ("ES", "NQ"):
        print(r, front(r, now), "stream", stream_name(r)[0])
    # self-check Dec 2026 roll
    for day in (dt.date(2026, 12, 10), dt.date(2026, 12, 11), dt.date(2026, 12, 12)):
        print(day, "ES", front("ES", dt.datetime(day.year, day.month, day.day)))
