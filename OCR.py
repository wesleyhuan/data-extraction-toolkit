import pytesseract
from PIL import Image
from pdf2image import convert_from_path
import os
from datetime import datetime
import json

def run_ocr(file_path, save_path="./output/ocr_outputs.jsonl"):
    """
    Support OCR for image (png, jpg) and PDF files.
    """
    ext = os.path.splitext(file_path)[-1].lower()

    # ── PDF file ──────────────────────────────────────
    if ext == ".pdf":
        try:
            pages = convert_from_path(file_path, dpi=300)  # convert to PIL Image
        except Exception as e:
            print(f"Error converting PDF: {e}")
            return ""

        all_text = []
        for i, page in enumerate(pages):
            page_gray = page.convert("L") # grayscale for better OCR accuracy
            try:
                text = pytesseract.image_to_string(page_gray)
                all_text.append(f"── Page {i+1} ──\n{text}")
            except Exception as e:
                print(f"Error on page {i+1}: {e}")

        full_text = "\n\n".join(all_text)

    # ── image path ──────────────────────────────────────
    elif ext in [".png", ".jpg", ".jpeg", ".bmp", ".tiff"]:
        try:
            image = Image.open(file_path).convert("L")
        except Exception as e:
            print(f"Error opening image: {e}")
            return ""

        try:
            full_text = pytesseract.image_to_string(image)
        except Exception as e:
            print(f"Error during OCR: {e}")
            return ""

    else:
        print(f"Unsupported file type: {ext}")
        return ""

    print("📄 OCR Output (first 500 chars):")
    print(full_text[:500])

    result = {
        "ocr": file_path,
        "extracted_at": datetime.now().isoformat(),
        "content": full_text
    }
    os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)
    with open(save_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")

    return full_text[:500]


if __name__ == "__main__":
    # test image
    run_ocr(r"test_data/image/image.png")

    # test PDF
    run_ocr(r"test_data/pdf/EE1.pdf")