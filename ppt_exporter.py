from pathlib import Path

from pptx import Presentation


def create_ppt(outline, path: str = "storage/exports/output.pptx") -> str:
    export_path = Path(path)
    export_path.parent.mkdir(parents=True, exist_ok=True)

    prs = Presentation()

    for slide in outline:
        slide_layout = prs.slides.add_slide(prs.slide_layouts[1])
        slide_layout.shapes.title.text = slide["title"]

        body = slide_layout.placeholders[1]
        # Ensure body has at least an empty string before appending
        body.text = ""
        for p in slide["points"]:
            body.text += p + "\n"

    prs.save(export_path)
    return str(export_path)

