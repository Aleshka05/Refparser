def test_imports() -> None:
    import refparser  # noqa: F401
    from refparser import __version__

    assert isinstance(__version__, str) and __version__
