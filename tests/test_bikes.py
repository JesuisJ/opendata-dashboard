from dashboard.transform.bikes import summarize_snapshot, top_stations


def row(i, mech, ebike, cap=20):
    return {
        "id": i,
        "name": i,
        "capacity": cap,
        "mechanical": mech,
        "ebike": ebike,
        "docks": cap - mech - ebike,
    }


def test_empty_list_gives_zero_totals():
    assert summarize_snapshot([])["bikes"] == 0


def test_empty_and_full_counts():
    s = summarize_snapshot([row("a", 0, 0), row("b", 10, 10), row("c", 3, 1)])
    assert (s["empty_stations"], s["full_stations"], s["stations"]) == (1, 1, 3)


def test_top_limits_count():
    rows = [row(str(i), i, 0) for i in range(15)]
    assert len(top_stations(rows)) == 10
    assert top_stations(rows)[0]["id"] == "14"


def test_top_includes_real_docks():
    r = row("a", 5, 2, cap=20)
    r["docks"] = 9  # differs from capacity - bikes (out-of-service docks)
    top = top_stations([r])[0]
    assert top["docks"] == 9
    assert set(top) == {"id", "name", "mechanical", "ebike", "docks", "capacity"}


def test_partial_counts_zero_bike_zero_dock_station_once():
    broken = {"id": "z", "name": "z", "capacity": 20, "mechanical": 0, "ebike": 0, "docks": 0}
    rows = [broken, row("a", 0, 0), row("b", 10, 10), row("c", 3, 1)]
    s = summarize_snapshot(rows)
    assert (s["empty_stations"], s["full_stations"], s["partial_stations"]) == (2, 2, 1)
