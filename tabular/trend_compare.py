"""Compare slopes on the same observed days, without selecting a winner."""
from itertools import combinations
from statistics import median

MAX_DAYS = 120


def compare(rows, days, slope):
    """Use actual elapsed days and retain the pair(s) defining the median."""
    n = len(days)
    if not 4 <= n <= MAX_DAYS:
        raise ValueError("comparison_days")
    values = [r[2] for r in rows]
    dates = [str(r[0]) for r in rows]
    pairs = sorted(((values[j]-values[i])/(days[j]-days[i]), i, j)
                   for i,j in combinations(range(n), 2))
    center = pairs[(len(pairs)-1)//2:len(pairs)//2+1]
    robust = median(x for x,_,_ in center)
    result = dict(slope=str(robust), pairs=len(pairs),
                  middle=[[dates[i],dates[j],str(x)] for x,i,j in center],
                  offset=str(median(y-robust*x for x,y in zip(days,values))))
    if n == 4:
        return result

    # Remove a whole date at a time, keeping at least four observed dates.
    # The remaining pair slopes are already in sorted order.
    total_x = sum(days)
    total_y = sum(values)
    total_xx = sum(x*x for x in days)
    total_xy = sum(x*y for x,y in zip(days,values))
    changes = []
    for k,(x,y) in enumerate(zip(days,values)):
        sx, sy = total_x-x, total_y-y
        fit = ((n-1)*(total_xy-x*y)-sx*sy)/((n-1)*(total_xx-x*x)-sx*sx)
        kept = [v for v,i,j in pairs if i != k and j != k]
        mid = median(kept[(len(kept)-1)//2:len(kept)//2+1])
        changes.append((abs(fit-slope), dates[k], str(fit), str(mid)))
    largest = max(delta for delta,*_ in changes)
    if largest:
        result["inspect"] = [rest for delta,*rest in changes if delta == largest]
    return result
