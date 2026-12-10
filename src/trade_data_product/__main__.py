"""Command-line entry point."""

from .main import run_product


if __name__ == "__main__":
    run_product(
        "fixtures/baseline/source_a.csv",
        "fixtures/baseline/source_b.csv",
        "config/approved/mappings.json",
    )
