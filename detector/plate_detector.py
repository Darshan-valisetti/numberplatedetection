import os
import re
import cv2
import numpy as np
import pytesseract

# -----------------------------
# Tesseract Path
# -----------------------------
pytesseract.pytesseract.tesseract_cmd = r"C:\Users\sunny\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"

TESSERACT_CANDIDATES = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    r"C:\Users\sunny\AppData\Local\Programs\Tesseract-OCR\tesseract.exe",
    "/usr/bin/tesseract",
    "/usr/local/bin/tesseract",
]

for path in TESSERACT_CANDIDATES:
    if os.path.exists(path):
        pytesseract.pytesseract.tesseract_cmd = path
        break


def detect_number_plate(image_file):
    """
    Detect and read vehicle number plate using OpenCV + Tesseract OCR.

    Returns:
        (plate_number, confidence, cropped_plate_image)
    """

    # -----------------------------
    # Read Image
    # -----------------------------
    image_file.seek(0)

    file_bytes = np.asarray(bytearray(image_file.read()), dtype=np.uint8)

    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    image_file.seek(0)

    if img is None:
        raise ValueError("Invalid image.")

    # -----------------------------
    # Resize Image
    # -----------------------------
    img = cv2.resize(img, None, fx=1.5, fy=1.5)

    original = img.copy()

    # -----------------------------
    # Grayscale
    # -----------------------------
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # -----------------------------
    # Noise Removal
    # -----------------------------
    gray = cv2.bilateralFilter(gray, 11, 17, 17)

    # -----------------------------
    # Sharpen Image
    # -----------------------------
    kernel = np.array([
        [-1,-1,-1],
        [-1, 9,-1],
        [-1,-1,-1]
    ])

    gray = cv2.filter2D(gray, -1, kernel)

    # -----------------------------
    # Threshold
    # -----------------------------
    _, thresh = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # -----------------------------
    # Resize Again
    # -----------------------------
    thresh = cv2.resize(
        thresh,
        None,
        fx=2,
        fy=2,
        interpolation=cv2.INTER_CUBIC
    )

    # -----------------------------
    # OCR Configuration
    # -----------------------------
    custom_config = (
        r'--oem 3 '
        r'--psm 11 '
        r'-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    )

    data = pytesseract.image_to_data(
        thresh,
        config=custom_config,
        output_type=pytesseract.Output.DICT
    )

    words = []
    confidences = []

    for i in range(len(data["text"])):

        text = data["text"][i].strip()

        try:
            conf = float(data["conf"][i])
        except:
            conf = -1

        if conf > 20 and len(text) > 0:
            words.append(text)
            confidences.append(conf)

    plate_number = "".join(words)

    # -----------------------------
    # Clean Output
    # -----------------------------
    plate_number = re.sub(
        r'[^A-Z0-9]',
        '',
        plate_number.upper()
    )

    # -----------------------------
    # Confidence
    # -----------------------------
    if len(confidences) > 0:
        confidence = round(sum(confidences) / len(confidences), 2)
    else:
        confidence = 0.0

    # -----------------------------
    # Try Regex
    # -----------------------------
    pattern = r'[A-Z]{2}[0-9]{1,2}[A-Z]{1,3}[0-9]{4}'

    match = re.search(pattern, plate_number)

    if match:
        plate_number = match.group(0)

    if plate_number == "":
        plate_number = "UNKNOWN"

    # Return the original image as cropped image
    cropped_plate_image = original

    return plate_number, confidence, cropped_plate_image