"""Convert outline (list of dicts) to/from a single string for model I/O."""

def outline_to_string(outline: list) -> str:
    """Serialize outline to a single string."""
    parts = []
    for s in outline:
        title = s.get("title", "Slide")
        points = s.get("points", [])
        line = f"SLIDE: {title} | " + " | ".join(points)
        parts.append(line)
    return " || ".join(parts)


def string_to_outline(s: str) -> list:
    """Parse model output string back to outline list."""
    outline = []
    for i, block in enumerate(s.split(" || "), 1):
        block = block.strip()
        if not block or not block.upper().startswith("SLIDE:"):
            continue
        rest = block[6:].strip()  # after "SLIDE:"
        if " | " in rest:
            title, points_str = rest.split(" | ", 1)
            title = title.strip()
            points = [p.strip() for p in points_str.split(" | ") if p.strip()]
        else:
            title = rest or f"Slide {i}"
            points = [rest] if rest else []
        outline.append({"slide": i, "title": title, "points": points})
    return outline if outline else []
