
import cv2
import numpy as np
import argparse
import zxingcpp
import time 

def show(name, image):
    cv2.imshow(name, image)

parser = argparse.ArgumentParser()
parser.add_argument("image", help="Input image path")
args = parser.parse_args()

# 1. Load image
image = cv2.imread(args.image, cv2.IMREAD_GRAYSCALE)
if image is None:
    raise RuntimeError("Cannot load image")

img_contrast = cv2.convertScaleAbs(image, alpha=1.8, beta=-50)



# --------------- Trivial method ----------------------------
start = time.perf_counter()

barcodes = zxingcpp.read_barcodes(img_contrast)
for barcode in barcodes:
    print('Found barcode:'
        f'\n Text:    "{barcode.text}"'
        f'\n Format:   {barcode.format}'
        f'\n Content:  {barcode.content_type}'
        f'\n Position: {barcode.position}')
if len(barcodes) == 0:
    print("Could not find any barcode.")

elapsed_us = (time.perf_counter() - start) * 1_000_000
print(f"Execution time: {elapsed_us:.2f} us")

#Scans the whole image, fails on distorted images

# --------------------------------------------------------------


print("--------------------------------------------------------------------")

# --------------- Preprocessing method ---------------------------
# scans only horisontal ones

start = time.perf_counter()


# 2. Sobel gradient
grad_x = cv2.Sobel(image, cv2.CV_32F, 1, 0, ksize=-1)
grad_x = cv2.convertScaleAbs(grad_x)

blur = cv2.blur(grad_x, (10, 10))
_, binary = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)




# 3. Find contours

def crop_horizontal_rect(img, box):
    pts = np.asarray(box, np.float32).reshape(4, 2)
    pts = pts[np.argsort(pts[:, 0])]

    left = pts[:2][np.argsort(pts[:2, 1])]
    right = pts[2:][np.argsort(pts[2:, 1])]
    src = np.array([left[0], right[0], right[1], left[1]], np.float32)

    w = max(1, round((np.linalg.norm(src[1]-src[0]) + np.linalg.norm(src[2]-src[3])) / 2))
    h = max(1, round((np.linalg.norm(src[3]-src[0]) + np.linalg.norm(src[2]-src[1])) / 2))

    dst = np.float32([[0, 0], [w-1, 0], [w-1, h-1], [0, h-1]])
    return cv2.warpPerspective(img, cv2.getPerspectiveTransform(src, dst), (w, h))


contours, _ = cv2.findContours(
    binary,
    cv2.RETR_EXTERNAL,
    cv2.CHAIN_APPROX_SIMPLE
)

result = image.copy()
candidates = []
i = 0
for contour in contours:
    area = cv2.contourArea(contour)

    if area < 2000:
        continue

    rect = cv2.minAreaRect(contour)
    (cx, cy), (w, h), angle = rect

    if min(w, h) == 0:
        continue

    pad = 4
    expanded_rect = ((cx, cy), (w + 2 * pad, h + 2 * pad), angle)
    box = cv2.boxPoints(expanded_rect).astype(np.int32)
    _, _, bounds_w, bounds_h = cv2.boundingRect(box)

    if bounds_w < bounds_h * 2:
        continue

    cropped = crop_horizontal_rect(img_contrast, box)
    #show(f"test {i}", cropped)
    i += 1

    barcodes = zxingcpp.read_barcodes(cropped)
    for barcode in barcodes:
        print(f'{i}: Found barcode:'
            f'\n Text:    "{barcode.text}"'
            f'\n Format:   {barcode.format}'
            f'\n Content:  {barcode.content_type}'
            f'\n Position: {barcode.position}')

    cv2.drawContours(
        result, [box], 0, (0, 255, 0), 2
    )

    candidates.append((area, box))

elapsed_us = (time.perf_counter() - start) * 1_000_000
print(f"Execution time: {elapsed_us:.2f} us")

show("Barcode candidates", result)


cv2.waitKey(0)
cv2.destroyAllWindows()