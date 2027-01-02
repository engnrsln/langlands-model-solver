"""Sensitivity of the time trend to repeated observations on the same date."""
from itertools import groupby
from operator import itemgetter
from statistics import mean


def summarize(rows):
    """Take one mean per observed day. Keep all original indices as evidence."""
    daily = []
    cells = []
    first = rows[0][0]
    total_x = total_y = total_xy = total_xx = 0
    for date, group in groupby(rows, key=itemgetter(0)):
        entries = list(group)
        x = (date-first).days
        y = mean(v for _, _, v in entries)
        daily.append((date, entries[0][1], y))
        cells.append(dict(date=str(date), rows=[i for _, i, _ in entries], mean=str(y)))
        total_x += x * len(entries)
        total_xx += x*x * len(entries)
        total_y += y * len(entries)
        total_xy += x*y * len(entries)
    n = len(rows)
    row_slope = (n*total_xy-total_x*total_y)/(n*total_xx-total_x**2)
    return daily, dict(days=cells, row_slope=str(row_slope))


def selection_range(summary, rows, weights, denominator):
    """The slope is linear in readings. Choose each endpoint by weight sign."""
    readings = {i:v for _, i, v in rows}
    low = high = 0
    for cell, weight in zip(summary["days"], weights):
        a = min(cell["rows"], key=readings.get)
        b = max(cell["rows"], key=readings.get)
        if weight < 0:
            a, b = b, a
        cell.update(weight=weight, lower_row=a, upper_row=b)
        low += weight*readings[a]
        high += weight*readings[b]
    summary.update(lower=str(low/denominator), upper=str(high/denominator),
                   denominator=denominator)
