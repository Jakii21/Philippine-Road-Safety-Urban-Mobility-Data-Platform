
import pdfplumber

from pathlib import Path


PDF_PATH = Path(
    r"C:\Users\Aiki\Desktop\Philippine Road Safety & Urban Mobility Data Platform\MMDA AADT Report.pdf"
)


def inspect_page_2():

    with pdfplumber.open(PDF_PATH) as pdf:

        page = pdf.pages[1]

        image = page.to_image(resolution=250)

        image.save("page_2_preview.png")

    print("Page 2 preview saved successfully.")
    print("Page dimensions:", page.width, "x", page.height)


if __name__ == "__main__":
    inspect_page_2()
