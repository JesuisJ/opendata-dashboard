from dashboard.demo.seed import rng_for, seed_for


def test_same_args_same_seed():
    assert seed_for("a", "b") == seed_for("a", "b")


def test_different_args_different_seed():
    assert seed_for("a", "b") != seed_for("a", "c")


def test_known_value_is_stable_across_processes():
    assert seed_for("a") == 3904355907


def test_rng_reproducible():
    assert rng_for("x").random() == rng_for("x").random()
