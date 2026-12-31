"""A bounded numerical probe, without certification or global exclusion."""
import mpmath

from .local import rational, require


def _probe(seed, digits):
    ctx = mpmath.mp.clone()
    ctx.dps = digits
    start = ctx.mpc(*(ctx.mpf(x.numerator)/x.denominator for x in seed))
    s = start
    for _ in range(14):
        if not (0 < s.real < 1 and 0 < s.imag <= 100 and abs(s-start) <= 1):
            break
        value = ctx.zeta(s)
        if abs(value) < ctx.mpf("1e-25"):
            return s, abs(value)
        derivative = ctx.zeta(s, derivative=1)
        if abs(derivative) < ctx.mpf("1e-15"):
            break
        s -= value/derivative
    return None


def investigate(seed):
    require(isinstance(seed, list) and len(seed) == 2)
    x, y = map(rational, seed)
    require(0 < x < 1 and 0 < y <= 100)
    report = dict(method="Riemann zeta Newton", version=mpmath.__version__,
                  digits=[35, 60], seed=seed, status="unresolved")
    low, high = [_probe((x,y), digits) for digits in report["digits"]]
    if low and high:
        s = high[0]
        drift = abs(s-low[0])
        report.update(drift=str(drift), residuals=[str(low[1]), str(high[1])])
        if drift < 1e-20:
            report.update(real=str(s.real), imaginary=str(s.imag),
                          distance=str(abs(s.real-0.5)), threshold="1e-18",
                          status="off_line_candidate" if abs(s.real-0.5) > 1e-18 else "near_line")
    return report
