# Doc Scanner and Deskew

A small FastAPI service that takes a photo of a document and gives back a cleaned up, deskewed scan. Built with OpenCV.

## Setup

1. Create a virtual environment and activate it
```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies
```bash
pip install fastapi uvicorn python-multipart opencv-python numpy
```

3. Run the server
```bash
python -m uvicorn main:app --reload
```
(use `python -m uvicorn`, not just `uvicorn` — otherwise it can pick up the wrong Python install and you'll get import errors)

4. Open http://127.0.0.1:8000/docs to test it in the browser, or use the curl command below.

## Pipeline

1. **Read the image** — uploaded file gets decoded to grayscale.
2. **Find the document** — Canny edges + contours, look for a 4-sided shape (the page boundary).
3. **Flatten it out** — perspective transform warps the page into a straight rectangle, removing the camera-angle distortion.
4. **Upscale** — image is scaled 2x so later steps have more detail to work with.
5. **Check for skew** — Hough line detection finds the dominant line angle to see if the page is still tilted.
6. **Threshold** — CLAHE + adaptive threshold to get that clean black-and-white scanned look.
7. **Correct skew** — rotate by the detected angle so text lines are straight.
8. **Return the result** — final image is sent back as a PNG.

If no document is found in the photo, the endpoint just returns an error instead of trying to process a bad image.

## Testing the endpoint

```bash
curl -X POST "http://127.0.0.1:8000/scan" \
  -F "file=@image1.jpeg" \
  --output result.png
```

This sends `image1.jpeg` to the `/scan` endpoint and saves the response as `result.png`.
