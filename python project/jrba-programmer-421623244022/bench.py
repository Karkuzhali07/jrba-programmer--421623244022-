"""Compare list, manual binary-search, and set membership timings."""

import random
import time

from algorithms import binary_search


# AI-assisted (VS Code AI); validated with focused tests.
def time_lookups(items, targets, contains):
    """Return the elapsed seconds for all target membership checks."""
    start_time = time.perf_counter()
    for target in targets:
        contains(target)
    return time.perf_counter() - start_time


# AI-assisted (VS Code AI); validated with focused tests.
def main():
    """Run 500 membership checks for each required input size."""
    lookup_count = 500
    print(f"{'n':>10} {'list (s)':>12} {'binary (s)':>12} {'set (s)':>12}")

    for size in (1_000, 10_000, 100_000, 1_000_000):
        numbers = list(range(size))
        number_set = set(numbers)
        targets = [random.randrange(size * 2) for _ in range(lookup_count)]

        list_seconds = time_lookups(numbers, targets, lambda value: value in numbers)
        binary_seconds = time_lookups(
            numbers, targets, lambda value: binary_search(numbers, value) != -1
        )
        set_seconds = time_lookups(number_set, targets, lambda value: value in number_set)

        print(
            f"{size:>10} {list_seconds:>12.6f} "
            f"{binary_seconds:>12.6f} {set_seconds:>12.6f}"
        )


if __name__ == "__main__":
    main()
