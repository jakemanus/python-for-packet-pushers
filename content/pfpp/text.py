"""Small helpers for writing lesson text."""


def rules(*items: str) -> str:
    """A `note`: the Python rules a question relies on, one bullet each (small HTML)."""
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
