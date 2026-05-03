"""Placeholder tests — Phase 0 smoke check. Real tests added per phase."""


def test_project_imports() -> None:
    """Verify the top-level package is importable."""
    import earningsiq
    assert earningsiq.__version__ == "0.1.0"


def test_placeholder_passes() -> None:
    """Dummy test so pytest exits 0 on a fresh checkout."""
    assert True
