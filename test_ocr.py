import pytesseract
from PIL import Image

# Tell Python where tesseract.exe is installed
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

print("Tesseract Path:", pytesseract.pytesseract.tesseract_cmd)

# Test image read (make sure test.png is in same folder)
img = Image.open("test.png")
text = pytesseract.image_to_string(img)

print("\nExtracted Text:")
print(text)
