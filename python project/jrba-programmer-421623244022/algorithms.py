"""Core searching, sorting, duplicate, heap, and route algorithms for VPS."""

from heapq import heapify, heappop, heappush
import csv
import json
import os


# AI-assisted (VS Code AI); validated with focused tests.
def binary_search(sorted_items, target):
    """Return the index of target in a sorted list, or -1 when it is absent."""
    low = 0
    high = len(sorted_items) - 1

    while low <= high:
        middle = (low + high) // 2
        if sorted_items[middle] == target:
            return middle
        if sorted_items[middle] < target:
            low = middle + 1
        else:
            high = middle - 1

    return -1


# AI-assisted (VS Code AI); validated with focused tests.
def merge_sort(items, key=None):
    """Return a new stable list ordered by each item or by its key."""
    key_function = key if key is not None else lambda item: item

    def sort_part(part):
        if len(part) < 2:
            return part

        middle = len(part) // 2
        left = sort_part(part[:middle])
        right = sort_part(part[middle:])
        merged = []
        left_index = 0
        right_index = 0

        while left_index < len(left) and right_index < len(right):
            if key_function(left[left_index]) <= key_function(right[right_index]):
                merged.append(left[left_index])
                left_index += 1
            else:
                merged.append(right[right_index])
                right_index += 1

        merged.extend(left[left_index:])
        merged.extend(right[right_index:])
        return merged

    return sort_part(list(items))


# AI-assisted (VS Code AI); validated with focused tests.
def find_duplicates(ids):
    """Return each repeated identifier once, in ascending order."""
    seen = set()
    duplicates = set()

    for parcel_id in ids:
        if parcel_id in seen:
            duplicates.add(parcel_id)
        else:
            seen.add(parcel_id)

    # Sorting is needed to meet the required A-Z output order.
    return sorted(duplicates)


# AI-assisted (VS Code AI); validated with focused tests.
def top_k_heaviest(parcels, k):
    """Return up to k parcel IDs by descending weight, then ascending ID."""
    if k <= 0:
        return []

    parcel_heap = [(-weight_kg, parcel_id) for parcel_id, weight_kg in parcels]
    heapify(parcel_heap)
    heaviest_ids = []

    while parcel_heap and len(heaviest_ids) < k:
        negative_weight, parcel_id = heappop(parcel_heap)
        heaviest_ids.append(parcel_id)

    return heaviest_ids


# AI-assisted (VS Code AI); validated with focused tests.
def build_graph(rows):
    """Build an undirected adjacency dictionary from town-to-town road rows."""
    graph = {}

    for town_a, town_b, distance_km in rows:
        graph.setdefault(town_a, {})[town_b] = distance_km
        graph.setdefault(town_b, {})[town_a] = distance_km

    return graph


# AI-assisted (VS Code AI); validated with focused tests.
def shortest_route(graph, start, end):
    """Return the shortest distance and route, or (None, []) when disconnected."""
    if start not in graph:
        raise ValueError(f"Unknown town: {start}")
    if end not in graph:
        raise ValueError(f"Unknown town: {end}")
    if start == end:
        return 0, [start]

    distances = {start: 0}
    previous_town = {}
    town_heap = [(0, start)]

    while town_heap:
        distance_so_far, town = heappop(town_heap)
        if distance_so_far != distances.get(town):
            continue
        if town == end:
            break

        for neighbour, road_distance in graph[town].items():
            new_distance = distance_so_far + road_distance
            if new_distance < distances.get(neighbour, float("inf")):
                distances[neighbour] = new_distance
                previous_town[neighbour] = town
                heappush(town_heap, (new_distance, neighbour))

    if end not in distances:
        return None, []

    route = [end]
    while route[-1] != start:
        route.append(previous_town[route[-1]])
    route.reverse()
    return distances[end], route


# AI-assisted (VS Code AI), checked by me
def export_parcel_data(parcels, path):
    """Export parcels to CSV or JSON based on the file suffix."""
    path_string = str(path)
    if path_string.lower().endswith(".json"):
        with open(path, "w", encoding="utf-8") as output_file:
            json.dump([parcel.to_dict() for parcel in parcels], output_file, indent=2)
        return

    with open(path, "w", encoding="utf-8", newline="") as output_file:
        writer = csv.writer(output_file)
        writer.writerow(["parcel_id", "sender", "destination", "weight_kg", "service", "status"])
        for parcel in parcels:
            writer.writerow([
                parcel.parcel_id,
                parcel.sender,
                parcel.destination,
                float(parcel.weight_kg),
                parcel.service,
                parcel.status,
            ])


# AI-assisted (VS Code AI), checked by me
def import_parcel_data(path):
    """Import a CSV or JSON parcel file and report malformed data safely."""
    path_string = str(path)
    if not os.path.isfile(path_string):
        print("File not found:", path_string)
        return []

    if path_string.lower().endswith(".json"):
        with open(path, "r", encoding="utf-8") as input_file:
            data = json.load(input_file)

        if not data:
            print("No parcels found in JSON data")
            return []

        for item in data:
            if "weight" in item and not isinstance(item["weight"], (int, float)):
                print("Invalid data type for weight")
            if not all(field in item for field in ("parcel_id", "sender", "destination", "weight", "service")):
                print("Missing fields in JSON data")
                continue
        return data

    parcels = []
    with open(path, "r", encoding="utf-8", newline="") as input_file:
        reader = csv.reader(input_file)
        for line_number, row in enumerate(reader, start=1):
            if len(row) < 5:
                print("Error processing line", line_number, ":", ",".join(row))
                continue
            parcels.append(row)
    return parcels
