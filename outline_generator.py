def generate_outline(text: str):
    # Very simple "AI mock": first 5 sentences become slides.
    sentences = [s.strip() for s in text.split(".") if s.strip()][:5]

    outline = []
    for i, sentence in enumerate(sentences):
        outline.append(
            {
                "slide": i + 1,
                "title": f"Slide {i + 1}",
                "points": [sentence],
            }
        )

    return outline

