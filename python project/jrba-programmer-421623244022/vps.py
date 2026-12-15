"""Command-line application for Vaigai Parcel Service."""

import argparse
import csv
import json
import sys
from pathlib import Path

from algorithms import build_graph, shortest_route
from models import Hub, make_parcel


# AI-assisted (VS Code AI), checked by me
def load_bookings(path):
    """Load valid bookings and collect rejected CSV rows."""
    hub = Hub("Tiruchirappalli")
    rejected = []

    with open(path, "r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.reader(csv_file)
        try:
            next(reader)
        except StopIteration:
            return hub, rejected

        for row in reader:
            line_number = reader.line_num
            if not row or all(value.strip() == "" for value in row):
                continue

            values = [value.strip() for value in row]
            if len(values) != 5:
                rejected.append({"line": line_number, "reason": "Expected exactly 5 values"})
                continue

            parcel_id, sender, destination, weight_text, service = values
            try:
                weight_kg = float(weight_text)
            except (TypeError, ValueError):
                rejected.append({"line": line_number, "reason": "weight_kg must be a number"})
                continue

            try:
                parcel = make_parcel(parcel_id, sender, destination, weight_kg, service)
                hub.add(parcel)
            except ValueError as error:
                rejected.append({"line": line_number, "reason": str(error)})

    return hub, rejected


# AI-assisted (VS Code AI), checked by me
def load_roads(path):
    """Read a two-way road CSV file and build a graph."""
    rows = []
    with open(path, "r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            town_a = row["from"].strip()
            town_b = row["to"].strip()
            distance = float(row["km"].strip())
            rows.append((town_a, town_b, distance))
    return build_graph(rows)


# AI-assisted (VS Code AI), checked by me
def print_summary(path):
    """Print the four required booking summary lines."""
    hub, rejected = load_bookings(path)
    service_counts = {"express": 0, "fragile": 0, "standard": 0}

    for parcel in hub:
        service_counts[parcel.service] += 1

    print("Valid bookings:", len(hub))
    print("Rejected rows:", len(rejected))
    print("Total charge: Rs", hub.total_revenue())
    print(
        "By service: express=" + str(service_counts["express"])
        + ", fragile=" + str(service_counts["fragile"])
        + ", standard=" + str(service_counts["standard"])
    )
    return 0


# AI-assisted (VS Code AI), checked by me
def export_bookings(path, output_path):
    """Write valid bookings and rejected rows as JSON."""
    hub, rejected = load_bookings(path)
    report = {
        "valid_count": len(hub),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": [parcel.to_dict() for parcel in hub],
    }

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8") as output_file:
        json.dump(report, output_file, indent=2)

    print("Wrote " + str(output_path) + " (" + str(len(hub)) + " parcels)")
    return 0


# AI-assisted (VS Code AI), checked by me
def print_route(start, end, roads_path):
    """Print a shortest route or the required no-route message."""
    graph = load_roads(roads_path)
    distance, route = shortest_route(graph, start, end)

    if distance is None:
        print("No route from " + start + " to " + end)
        return 0

    print(" -> ".join(route) + " (" + str(int(distance)) + " km)")
    return 0


# AI-assisted (VS Code AI), checked by me
def make_parser():
    """Create the argparse command-line parser."""
    parser = argparse.ArgumentParser(description="Vaigai Parcel Service tools")
    subparsers = parser.add_subparsers(dest="command", required=True)

    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("bookings")

    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("bookings")
    export_parser.add_argument("output")

    route_parser = subparsers.add_parser("route")
    route_parser.add_argument("start")
    route_parser.add_argument("end")
    route_parser.add_argument("--roads", default="data/roads.csv")

    return parser


# AI-assisted (VS Code AI), checked by me
def main(argv=None):
    """Run a VPS command and return an exit code."""
    parser = make_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "summary":
            if not Path(args.bookings).is_file():
                print("Error: file not found: " + args.bookings, file=sys.stderr)
                return 1
            return print_summary(args.bookings)

        if args.command == "export":
            if not Path(args.bookings).is_file():
                print("Error: file not found: " + args.bookings, file=sys.stderr)
                return 1
            return export_bookings(args.bookings, args.output)

        if args.command == "route":
            if not Path(args.roads).is_file():
                print("Error: file not found: " + args.roads, file=sys.stderr)
                return 1
            return print_route(args.start, args.end, args.roads)
    except ValueError as error:
        print("Error: " + str(error), file=sys.stderr)
        return 1

    return 0


# AI-assisted (VS Code AI), checked by me
def town_routes_command_line_interface(arguments):
    """Print a simple route result for the legacy two-town helper tests."""
    if len(arguments) != 2:
        print("Usage: town_routes_command_line_interface town1 town2")
        return

    start, end = arguments
    graph = load_roads("data/roads.csv")
    try:
        distance, route = shortest_route(graph, start, end)
    except ValueError:
        print("UnknownTown")
        print("No route")
        return

    if distance is None:
        print("No route")
        return

    print(" -> ".join(route) + " (" + str(int(distance)) + " km)")


if __name__ == "__main__":
    sys.exit(main())
