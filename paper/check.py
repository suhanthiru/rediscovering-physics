"""Compare every page's text, source links and drawing commands after rebuilding."""

from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfReader

from .build import main as build
from .layout import PDF


def pages(path):
    pdf = PdfReader(path)
    if len(pdf.pages) != 11:
        raise ValueError("unexpected page count")
    for page in pdf.pages:
        yield (
            page.extract_text(),
            [r.get_object()["/A"]["/URI"] for r in page["/Annots"]],
            page.get_contents().get_data(),
        )


def main():
    with TemporaryDirectory() as folder:
        target = Path(folder) / "report.pdf"
        build(target)
        for i, (old, new) in enumerate(
            zip(pages(PDF), pages(target), strict=True), start=1
        ):
            if old != new:
                raise ValueError(f"Rebuild page {i} with python -m paper.build")
        print("All eleven pages agree.")


if __name__ == "__main__":
    main()
