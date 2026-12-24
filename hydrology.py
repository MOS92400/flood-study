"""Hydrology for a flood protection study: rain, runoff, and the flood that follows.

Units are metric: mm for rain, km2 for area, m3/s for flow, hours for time.
"""
import math


def gumbel(rains, return_period):
    """Rain expected once every N years, fitted with the Gumbel method.

    Hydrology uses it because yearly maxima tend to follow this shape.
    """
    n = len(rains)
    if n < 5:
        raise ValueError("Fit this on at least five years of yearly maxima.")
    if return_period <= 1:
        raise ValueError("A return period must be above 1 year.")
    mean = sum(rains) / n
    sd = math.sqrt(sum((r - mean) ** 2 for r in rains) / (n - 1))
    # Reduced variate: how far above the average this return period sits.
    y = -math.log(-math.log(1 - 1 / return_period))
    # Gumbel's constants for a large sample.
    return mean + sd * (y - 0.5772) / 1.2825


def curve_number_runoff(rain_mm, cn):
    """How much of the rain runs off, by the Soil Conservation Service method.

    cn runs from about 30 (sand and forest) to 98 (asphalt).
    """
    if not 30 <= cn <= 100:
        raise ValueError("A curve number runs from 30 to 100.")
    s = 25400 / cn - 254          # Water the ground can still absorb, in mm.
    start = 0.2 * s               # Nothing runs off before this much has fallen.
    if rain_mm <= start:
        return 0.0
    return (rain_mm - start) ** 2 / (rain_mm + 0.8 * s)


def rational_peak(c, intensity_mm_h, area_km2):
    """Peak flow from a small catchment: Q = C i A, in m3/s."""
    if not 0 <= c <= 1:
        raise ValueError("The runoff coefficient runs from 0 to 1.")
    return c * intensity_mm_h / 1000 * area_km2 * 1e6 / 3600


def time_of_concentration(length_km, drop_m):
    """Kirpich: how long the water takes to cross the catchment, in hours."""
    if length_km <= 0 or drop_m <= 0:
        raise ValueError("Give a length and a drop above zero.")
    slope = drop_m / (length_km * 1000)
    return 0.0195 * (length_km * 1000) ** 0.77 * slope ** -0.385 / 60


def unit_hydrograph(area_km2, tc_h, step_h=0.5):
    """A triangle: the flow from 1 mm of runoff, hour by hour.

    Peak at 0.6 of the time of concentration after the rain, then a longer tail.
    """
    rise = 0.6 * tc_h + step_h / 2
    base = 2.67 * rise
    # The standard constant 2.08 is for one cm of runoff, so a tenth of it per mm.
    peak = 0.208 * area_km2 / rise         # m3/s per mm of runoff.
    steps = int(math.ceil(base / step_h)) + 1
    out = []
    for i in range(steps):
        t = i * step_h
        if t <= rise:
            out.append(peak * t / rise)
        else:
            out.append(max(0.0, peak * (base - t) / (base - rise)))
    return out


def flood(rain_steps_mm, cn, area_km2, tc_h, step_h=0.5):
    """The whole flood: rain over time, through the soil, then through the catchment."""
    unit = unit_hydrograph(area_km2, tc_h, step_h)
    # Each step of rain adds the runoff it creates, shifted in time.
    total, runoff = 0.0, []
    for rain in rain_steps_mm:
        before = curve_number_runoff(total, cn)
        total += rain
        runoff.append(curve_number_runoff(total, cn) - before)
    flow = [0.0] * (len(runoff) + len(unit))
    for i, r in enumerate(runoff):
        for j, u in enumerate(unit):
            flow[i + j] += r * u
    return flow


def dam_storage(flow, release, step_h=0.5):
    """Water a dam must hold to never release more than `release`, in cubic metres."""
    held, worst = 0.0, 0.0
    for q in flow:
        held = max(0.0, held + (q - release) * step_h * 3600)
        worst = max(worst, held)
    return worst


def channel_depth(flow, width_m, slope, roughness=0.03):
    """Water depth in a wide channel, from Manning's formula."""
    if min(flow, width_m, slope, roughness) <= 0:
        raise ValueError("Every value here must be above zero.")
    # A wide channel: the hydraulic radius is about the depth.
    return (flow * roughness / (width_m * math.sqrt(slope))) ** 0.6
