
"""Conservative numerical aggregation for independent visit marginals."""

from math import exp, fsum, isfinite, log


SCREEN_MARGIN = 1e-12


def independent_product_upper(marginals):
    """Aggregate rounded CDF values stably; fail open on invalid inputs.

    At the registered rejection thresholds (0.90–0.99), a rounded tail
    zero or log-product underflow cannot change the classification.
    Switching to logs avoids intermediate underflow. The caller retains
    the existing absolute screening margin.
    """
    values = tuple(float(x) for x in marginals)
    if any(not isfinite(p) or not 0 <= p <= 1 for p in values):
        return None
    if len(values) < 2:
        return values[0] if values else 1.0
    if 0.0 in values:
        return 0.0
    return min(min(values), exp(fsum(log(p) for p in values if p < 1.0)))
