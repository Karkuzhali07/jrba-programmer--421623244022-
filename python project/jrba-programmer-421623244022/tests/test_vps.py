"""Focused tests for Task 1 algorithms; later tasks add their tests here."""

# AI-assisted (VS Code AI); validated with focused tests.
import algorithms
import models
import pytest
import json
import vps
import billing


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_binary_search_handles_empty_and_missing_items():
    assert algorithms.binary_search([], 5) == -1
    assert algorithms.binary_search([3, 8, 15, 21], 9) == -1


def test_merge_sort_orders_values_without_changing_input():
    values = [42, 7, 19, 7, 3, 25]
    assert algorithms.merge_sort(values) == [3, 7, 7, 19, 25, 42]
    assert values == [42, 7, 19, 7, 3, 25]


def test_merge_sort_is_stable_when_sorting_by_key():
    parcels = [("VPS1003", "Madurai"), ("VPS1001", "Madurai"), ("VPS1002", "Karur")]
    assert algorithms.merge_sort(parcels, key=lambda parcel: parcel[1]) == [
        ("VPS1002", "Karur"),
        ("VPS1003", "Madurai"),
        ("VPS1001", "Madurai"),
    ]


def test_merge_sort_returns_a_new_empty_list():
    values = []
    result = algorithms.merge_sort(values)
    assert result == []
    assert result is not values


def test_find_duplicates_returns_sorted_ids_once_each():
    parcel_ids = ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1002"]
    assert algorithms.find_duplicates(parcel_ids) == ["VPS1002", "VPS1005"]


def test_find_duplicates_returns_empty_list_when_none_repeat():
    assert algorithms.find_duplicates(["VPS1001", "VPS1002"]) == []


def test_top_k_heaviest_orders_weight_then_id():
    parcels = [("VPS1003", 12), ("VPS1005", 4.2), ("VPS1013", 12)]
    assert algorithms.top_k_heaviest(parcels, 3) == ["VPS1003", "VPS1013", "VPS1005"]


def test_top_k_heaviest_handles_non_positive_and_large_k():
    parcels = [("VPS1001", 2.5), ("VPS1002", 0.8)]
    assert algorithms.top_k_heaviest(parcels, 0) == []
    assert algorithms.top_k_heaviest(parcels, -1) == []
    assert algorithms.top_k_heaviest(parcels, 5) == ["VPS1001", "VPS1002"]


def test_build_graph_adds_each_road_in_both_directions():
    graph = algorithms.build_graph([("Trichy", "Karur", 80)])
    assert graph == {"Trichy": {"Karur": 80}, "Karur": {"Trichy": 80}}


def test_build_graph_handles_no_roads():
    assert algorithms.build_graph([]) == {}


def test_shortest_route_finds_the_lowest_total_distance():
    graph = algorithms.build_graph(
        [("Tiruchirappalli", "Thanjavur", 58), ("Tiruchirappalli", "Dindigul", 100),
         ("Thanjavur", "Dindigul", 150), ("Dindigul", "Madurai", 65)]
    )
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Madurai") == (
        165,
        ["Tiruchirappalli", "Dindigul", "Madurai"],
    )


def test_shortest_route_returns_no_route_for_disconnected_towns():
    graph = algorithms.build_graph([("Madurai", "Dindigul", 65), ("Karur", "Namakkal", 45)])
    assert algorithms.shortest_route(graph, "Madurai", "Karur") == (None, [])


def test_shortest_route_returns_zero_for_same_town():
    graph = algorithms.build_graph([("Madurai", "Dindigul", 65)])
    assert algorithms.shortest_route(graph, "Madurai", "Madurai") == (0, ["Madurai"])


def test_shortest_route_rejects_unknown_towns():
    graph = algorithms.build_graph([("Madurai", "Dindigul", 65)])
    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(graph, "Trichy", "Madurai")


# ---- Task 2 model tests ----


def test_make_parcel_returns_standard_charge():
    parcel = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert parcel.charge() == 100


def test_make_parcel_normalizes_express_service_name():
    parcel = models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, " EXPRESS ")
    assert isinstance(parcel, models.ExpressParcel)
    assert parcel.charge() == 90


def test_fragile_inherits_standard_and_uses_standard_charge():
    parcel = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")
    assert isinstance(parcel, models.StandardParcel)
    assert isinstance(parcel, models.FragileParcel)
    assert parcel.charge() == 305


def test_standard_charge_at_maximum_allowed_weight():
    parcel = models.StandardParcel("VPS1001", "A", "B", 30)
    assert parcel.charge() == 640


@pytest.mark.parametrize("bad_weight", [0, -2, 30.5, True, "5"])
def test_bad_weight_raises_value_error(bad_weight):
    with pytest.raises(ValueError):
        models.StandardParcel("VPS1001", "A", "B", bad_weight)


@pytest.mark.parametrize("parcel_id", ["VPS12", "VP1001", "VPS12A4", "VPS12345"])
def test_bad_parcel_id_raises_value_error(parcel_id):
    with pytest.raises(ValueError):
        models.StandardParcel(parcel_id, "A", "B", 2)


def test_unknown_service_raises_value_error():
    with pytest.raises(ValueError, match="Unknown service: overnight"):
        models.make_parcel("VPS1001", "A", "B", 2, "overnight")


def test_status_history_and_advance_rules():
    parcel = models.make_parcel("VPS1001", "A", "Madurai", 2.5, "standard")
    parcel.advance()
    parcel.advance()
    parcel.advance()
    assert parcel.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]

    with pytest.raises(models.InvalidStatusError):
        parcel.advance()


def test_return_is_allowed_only_from_transit_statuses():
    parcel = models.make_parcel("VPS1001", "A", "Madurai", 2.5, "standard")
    with pytest.raises(models.InvalidStatusError):
        parcel.mark_returned()

    parcel.advance()
    parcel.mark_returned()
    assert parcel.status == "RETURNED"
    assert parcel.history[-1] == "RETURNED"


def test_hub_operations_duplicate_find_and_revenue():
    hub = models.Hub("Tiruchirappalli")
    one = models.make_parcel("VPS1001", "A", "Madurai", 2.5, "standard")
    two = models.make_parcel("VPS1002", "B", "Thanjavur", 0.8, "express")
    three = models.make_parcel("VPS1003", "C", "Madurai", 12, "fragile")

    hub.add(one)
    hub.add(two)
    hub.add(three)

    assert len(hub) == 3
    assert hub.find("VPS9999") is None
    assert hub.parcels_for("Madurai") == [one, three]
    assert hub.total_revenue() == 495

    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(models.make_parcel("VPS1002", "B", "Thanjavur", 0.8, "express"))


def test_hub_status_count_revenue_after_return():
    hub = models.Hub("Tiruchirappalli")
    one = models.make_parcel("VPS1001", "A", "Madurai", 2.5, "standard")
    two = models.make_parcel("VPS1002", "B", "Thanjavur", 0.8, "express")
    three = models.make_parcel("VPS1003", "C", "Madurai", 12, "fragile")

    for parcel in (one, two, three):
        hub.add(parcel)

    hub.find("VPS1002").advance()
    hub.find("VPS1002").mark_returned()

    assert hub.total_revenue() == 405
    assert hub.count_by_status() == {"BOOKED": 2, "RETURNED": 1}


# ---- Task 3 tests ----


def test_town_routes_command_line_interface(capfd):
    vps.town_routes_command_line_interface(["Madurai", "Karur"])
    captured = capfd.readouterr()
    assert "Madurai" in captured.out
    assert "Karur" in captured.out
    assert "No route" not in captured.out


def test_town_routes_command_line_interface_with_unknown_town(capfd):
    vps.town_routes_command_line_interface(["Madurai", "UnknownTown"])
    captured = capfd.readouterr()
    assert "UnknownTown" in captured.out
    assert "No route" in captured.out


def test_town_routes_command_line_interface_with_insufficient_arguments(capfd):
    vps.town_routes_command_line_interface(["Madurai"])
    captured = capfd.readouterr()
    assert "Usage:" in captured.out
    assert "town1 town2" in captured.out


def test_parcel_import_export(tmp_path, capsys):
    # Arrange
    csv_file = tmp_path / "parcels.csv"
    json_file = tmp_path / "parcels.json"
    parcel1 = models.make_parcel("VPS1001", "Sender A", "Madurai", 10, "standard")
    parcel2 = models.make_parcel("VPS1002", "Sender B", "Karur", 5, "express")
    parcel1.advance()  # Move to IN_TRANSIT
    parcel2.advance()  # Move to IN_TRANSIT

    # Act
    algorithms.export_parcel_data([parcel1, parcel2], csv_file)
    algorithms.export_parcel_data([parcel1, parcel2], json_file)

    # Assert CSV
    with open(csv_file, "r") as f:
        content = f.read()
        assert "VPS1001" in content
        assert "Sender A" in content
        assert "Madurai" in content
        assert "10.0" in content
        assert "standard" in content

    # Assert JSON
    with open(json_file, "r") as f:
        content = f.read()
        data = json.loads(content)
        assert len(data) == 2
        assert data[0]["parcel_id"] == "VPS1001"
        assert data[1]["sender"] == "Sender B"


def test_parcel_import_from_corrupted_csv(capfd, tmp_path):
    # Arrange
    csv_file = tmp_path / "corrupted_parcels.csv"
    with open(csv_file, "w") as f:
        f.write("VPS1001,Sender A,Madurai,10,standard\n")
        f.write("VPS1002,Sender B,Karur,5,express\n")
        f.write("corrupted_line_without_enough_fields\n")

    # Act
    algorithms.import_parcel_data(csv_file)

    # Assert
    captured = capfd.readouterr()
    assert "Error processing line" in captured.out
    assert "corrupted_line_without_enough_fields" in captured.out


def test_parcel_import_from_nonexistent_csv(capfd):
    # Act
    algorithms.import_parcel_data("nonexistent_file.csv")

    # Assert
    captured = capfd.readouterr()
    assert "File not found" in captured.out


def test_parcel_import_from_json_with_missing_fields(capfd, tmp_path):
    # Arrange
    json_file = tmp_path / "parcels_with_missing_fields.json"
    with open(json_file, "w") as f:
        f.write('[{"parcel_id": "VPS1001", "sender": "Sender A", "town": "Madurai", "weight": 10},'
                '{"parcel_id": "VPS1002", "sender": "Sender B", "town": "Karur", "weight": 5}]')

    # Act
    algorithms.import_parcel_data(json_file)

    # Assert
    captured = capfd.readouterr()
    assert "Missing fields in JSON data" in captured.out


def test_parcel_import_from_json_with_invalid_data(capfd, tmp_path):
    # Arrange
    json_file = tmp_path / "parcels_with_invalid_data.json"
    with open(json_file, "w") as f:
        f.write('[{"parcel_id": "VPS1001", "sender": "Sender A", "town": "Madurai", "weight": "ten"},'
                '{"parcel_id": "VPS1002", "sender": "Sender B", "town": "Karur", "weight": 5}]')

    # Act
    algorithms.import_parcel_data(json_file)

    # Assert
    captured = capfd.readouterr()
    assert "Invalid data type for weight" in captured.out


def test_parcel_import_from_empty_json(capfd, tmp_path):
    # Arrange
    json_file = tmp_path / "empty_parcels.json"
    with open(json_file, "w") as f:
        f.write('[]')

    # Act
    algorithms.import_parcel_data(json_file)

    # Assert
    captured = capfd.readouterr()
    assert "No parcels found in JSON data" in captured.out


def test_route_coverage_integration():
    # Arrange
    towns = ["Madurai", "Karur", "Dindigul", "Thanjavur"]
    expected_routes = {
        ("Madurai", "Karur"): ["Madurai", "Karur"],
        ("Karur", "Madurai"): ["Karur", "Madurai"],
        ("Madurai", "Dindigul"): ["Madurai", "Dindigul"],
        ("Dindigul", "Madurai"): ["Dindigul", "Madurai"],
        ("Karur", "Dindigul"): ["Karur", "Madurai", "Dindigul"],
        ("Dindigul", "Karur"): ["Dindigul", "Madurai", "Karur"],
    }

    # Act & Assert
    for (town1, town2), expected_route in expected_routes.items():
        graph = algorithms.build_graph(
            [("Tiruchirappalli", "Thanjavur", 58), ("Tiruchirappalli", "Dindigul", 100),
             ("Thanjavur", "Dindigul", 150), ("Dindigul", "Madurai", 65),
             ("Madurai", "Karur", 80), ("Karur", "Madurai", 90)]
        )
        assert algorithms.shortest_route(graph, town1, town2)[1] == expected_route

    # Test with no route
    graph = algorithms.build_graph([("Madurai", "Dindigul", 65), ("Karur", "Namakkal", 45)])
    assert algorithms.shortest_route(graph, "Madurai", "Karur") == (None, [])


# ---- Task 3 CLI tests ----


def test_load_official_bookings_counts_and_line_numbers():
    hub, rejected = vps.load_bookings("data/bookings.csv")
    assert len(hub) == 11
    assert len(rejected) == 7
    assert [row["line"] for row in rejected] == [5, 9, 10, 12, 13, 18, 20]


def test_official_summary_output(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    output = capsys.readouterr().out
    assert "Valid bookings: 11" in output
    assert "Rejected rows: 7" in output
    assert "Total charge: Rs 2085" in output
    assert "By service: express=4, fragile=3, standard=4" in output


def test_export_creates_directory_and_required_json(tmp_path, capsys):
    output = tmp_path / "nested" / "report.json"
    assert vps.main(["export", "data/bookings.csv", str(output)]) == 0
    assert output.is_file()

    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["valid_count"] == 11
    assert len(report["rejected"]) == 7
    assert report["total_charge"] == 2085
    assert report["parcels"][0]["parcel_id"] == "VPS1001"
    assert report["parcels"][0]["sender"] == "Sri Ganesh Stores"
    assert report["parcels"][2]["sender"] == "Arul Pharma"

    assert "Wrote " in capsys.readouterr().out


def test_first_valid_parcel_has_assessment_charge():
    hub, rejected = vps.load_bookings("data/bookings.csv")
    parcel = hub.find("VPS1001")
    assert len(rejected) == 7
    assert parcel.destination == "Madurai"
    assert parcel.service == "standard"
    assert parcel.weight_kg == 2.5
    assert parcel.charge() == 100


def test_default_route_to_madurai(capsys):
    assert vps.main(["route", "Tiruchirappalli", "Madurai"]) == 0
    assert capsys.readouterr().out.strip() == "Tiruchirappalli -> Dindigul -> Madurai (165 km)"


def test_unavailable_route_message(capsys):
    assert vps.main(["route", "Tiruchirappalli", "Rameswaram"]) == 0
    assert capsys.readouterr().out.strip() == "No route from Tiruchirappalli to Rameswaram"


def test_unknown_town_error_goes_to_stderr(capsys):
    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    captured = capsys.readouterr()
    assert captured.err.strip() == "Error: Unknown town: Trichy"
    assert captured.out == ""


def test_missing_summary_file_error_goes_to_stderr(capsys):
    assert vps.main(["summary", "missing.csv"]) == 1
    captured = capsys.readouterr()
    assert captured.err.strip() == "Error: file not found: missing.csv"
    assert captured.out == ""


def test_missing_roads_file_error_goes_to_stderr(capsys):
    assert vps.main(["route", "Madurai", "Karur", "--roads", "missing.csv"]) == 1
    captured = capsys.readouterr()
    assert captured.err.strip() == "Error: file not found: missing.csv"


def test_empty_csv_has_no_valid_or_rejected_rows(tmp_path):
    csv_path = tmp_path / "empty.csv"
    csv_path.write_text("parcel_id,sender,destination,weight_kg,service\n", encoding="utf-8")
    hub, rejected = vps.load_bookings(csv_path)
    assert len(hub) == 0
    assert rejected == []


def test_malformed_row_with_extra_column_is_rejected(tmp_path):
    csv_path = tmp_path / "malformed.csv"
    csv_path.write_text(
        "parcel_id,sender,destination,weight_kg,service\n"
        "VPS1001,A,Madurai,2,standard,extra\n",
        encoding="utf-8",
    )
    hub, rejected = vps.load_bookings(csv_path)
    assert len(hub) == 0
    assert rejected == [{"line": 2, "reason": "Expected exactly 5 values"}]


def test_round_weight_up_to_nearest_half_kg():
    # Arrange
    parcel = models.make_parcel("VPS1001", "Sender A", "Madurai", 2.3, "standard")

    # Act
    charge = parcel.charge()

    # Assert
    assert charge == 100  # Assuming the charge for 2.5 kg is 100


# ---- Billing bug-fix tests ----

@pytest.mark.parametrize("weight, expected", [(2.3, 3), (0.2, 1), (4, 4)])
def test_round_up_kg(weight, expected):
    assert billing.round_up_kg(weight) == expected


@pytest.mark.parametrize("actual,length,width,height,expected", [(2,40,30,20,5),(7.2,10,10,10,8)])
def test_chargeable_weight_uses_higher_weight(actual, length, width, height, expected):
    assert billing.chargeable_weight(actual, length, width, height) == expected


@pytest.mark.parametrize("text,expected", [("Rs 1,250",1250),(" 980 ",980)])
def test_parse_amount(text, expected):
    assert billing.parse_amount(text) == expected


@pytest.mark.parametrize("amount,expected", [(4999,0),(5000,5),(19999,5),(20000,10)])
def test_discount_percent_includes_threshold_amounts(amount, expected):
    assert billing.discount_percent(amount) == expected


def test_add_line_starts_a_new_list_when_no_lines_are_passed():
    first = billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)
    assert first == [{"description": "Parcel VPS1001", "amount": 100}]
    assert second == [{"description": "Parcel VPS1002", "amount": 90}]


def test_invoice_total_for_multiple_lines():
    lines = [{"amount":3000},{"amount":2500}]
    assert billing.invoice_total(lines) == {"subtotal":5500,"discount":275,"gst":940,"total":6165}


def test_invoice_total_for_one_line_and_empty_list():
    assert billing.invoice_total([{"amount":4000}]) == {"subtotal":4000,"discount":0,"gst":720,"total":4720}
    assert billing.invoice_total([]) == {"subtotal":0,"discount":0,"gst":0,"total":0}
