from pathlib import Path

from pptx import Presentation


def create_ppt(outline, path: str = "storage/exports/output.pptx") -> str:
    export_path = Path(path)
    export_path.parent.mkdir(parents=True, exist_ok=True)

    prs = Presentation()

    for slide in outline:
        slide_layout = prs.slides.add_slide(prs.slide_layouts[1])
        title = slide.get("title", "Slide")
        slide_layout.shapes.title.text = title if title else "Slide"

        body = slide_layout.placeholders[1]
        body.text = ""
        for p in slide.get("points", []) or []:
            body.text += (p if isinstance(p, str) else str(p)) + "\n"

    prs.save(export_path)
    return str(export_path)
