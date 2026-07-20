from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse
import io
import cv2
import numpy as np
from app import perspective_transform, detect_skew,apply_adaptive_threshold,skew_correction,contour_approximation

app = FastAPI()

@app.post("/scan")
async def scan(file: UploadFile = File(...)):
    contents = await file.read()
    np_arr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(np_arr, cv2.IMREAD_GRAYSCALE)

    doc_contour = contour_approximation(image)
    if doc_contour is None:
        return {"error": "Document not detected"}
    
    warped = perspective_transform(image, doc_contour)
    upscaled = cv2.resize(warped, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
    angle = detect_skew(upscaled)
    thresh = apply_adaptive_threshold(upscaled)
    result = skew_correction(thresh, angle)

    _, encoded = cv2.imencode(".png", result)
    return StreamingResponse(io.BytesIO(encoded.tobytes()), media_type="image/png")