"""A flood protection study for one small desert city, printed as a report."""
from hydrology import *

# Thirty years of the heaviest daily rain, in mm. Invented, but shaped like real
# desert records: dry most years, then one very wet one.
YEARLY_MAX = [8, 2, 31, 5, 0, 14, 3, 48, 7, 1, 22, 6, 0, 11, 64, 4, 9, 2, 18, 5,
              0, 27, 12, 3, 41, 8, 1, 16, 6, 35]

AREA = 14.0        # km2
LENGTH, DROP = 7.5, 240.0
CN = 86            # Bare rocky ground with little soil: most of the rain runs off.
CITY_CHANNEL = 12.0


def shape(total_mm, hours=6, step=0.5):
    """Spreads a day's rain over a storm: light, heavy in the middle, light again."""
    steps = int(hours / step)
    weights = [1 - abs(i - (steps - 1) / 2) / ((steps - 1) / 2) * 0.8 for i in range(steps)]
    s = sum(weights)
    return [total_mm * w / s for w in weights]


def main():
    tc = time_of_concentration(LENGTH, DROP)
    print(f"Catchment: {AREA} km2, stream {LENGTH} km, drop {DROP} m")
    print(f"Time of concentration: {tc:.2f} hours\n")

    print("Return period   Rain (mm)   Runoff (mm)   Peak flow (m3/s)")
    peaks = {}
    for years in (10, 25, 50, 100):
        rain = gumbel(YEARLY_MAX, years)
        runoff = curve_number_runoff(rain, CN)
        flow = flood(shape(rain), CN, AREA, tc)
        peaks[years] = max(flow)
        print(f"{years:>11} {rain:>11.1f} {runoff:>13.1f} {max(flow):>18.1f}")

    design = peaks[100]
    print(f"\nThe design flood is the 100-year one: {design:.0f} m3/s.")

    depth = channel_depth(design, CITY_CHANNEL, 0.012)
    print(f"In the {CITY_CHANNEL:.0f} m channel through the city it would run {depth:.2f} m deep.")

    print("\nTwo schemes\n")
    safe = design * 0.25
    hundred = flood(shape(gumbel(YEARLY_MAX, 100)), CN, AREA, tc)
    store = dam_storage(hundred, safe)
    print(f"1. A dam upstream, releasing at most {safe:.0f} m3/s.")
    print(f"   It must hold {store / 1e6:.2f} million m3, about {store / AREA / 1e6 * 1000:.0f} mm over the catchment.")
    print(f"   The channel then needs {channel_depth(safe, CITY_CHANNEL, 0.012):.2f} m of depth.")

    wide = 30.0
    print(f"\n2. No dam: widen the channel to {wide:.0f} m and line it.")
    print(f"   Depth becomes {channel_depth(design, wide, 0.012, 0.016):.2f} m, but the full flood")
    print("   still arrives at the city, and the land for it must be cleared.")

    print("\nThe dam costs more and needs a site. The channel is cheaper and faster,")
    print("but it moves the problem downstream instead of holding it. A real study")
    print("scores both on cost, land, environment, and what happens if they fail.")


if __name__ == "__main__":
    main()
