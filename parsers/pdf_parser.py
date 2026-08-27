from pathlib import Path
from pypdf import PdfReader
def read_pdf(
    file_path: Path
) -> str:

    reader = PdfReader(
        str(file_path)
    )

    text = ""

    for page_number, page in enumerate(
        reader.pages,
        start=1
    ):

        try:

            page_text = page.extract_text()

        except Exception as e:

            print(
                f"Warning: Could not read PDF page "
                f"{page_number}: {e}"
            )

            continue

        if page_text:

            text += page_text + "\n"

    return text
