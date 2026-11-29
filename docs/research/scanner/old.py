def show(name, image):
    cv2.imshow(name, image)

# 1. Load image
image = cv2.imread(args.image, cv2.IMREAD_GRAYSCALE)
if image is None:
    raise RuntimeError("Cannot load image")

img_contrast = cv2.convertScaleAbs(image, alpha=1.8, beta=-50)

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

    box = cv2.boxPoints(rect).astype(np.int32)
    _, _, bounds_w, bounds_h = cv2.boundingRect(box)

    if bounds_w < bounds_h * 2:
        continue

    show(f"test {i}", crop_horizontal_rect(img_contrast, box))
    i += 1

    cv2.drawContours(
        result, [box], 0, (0, 255, 0), 2
    )

    candidates.append((area, box))

show("Barcode candidates", result)


elapsed_us = (time.perf_counter() - start) * 1_000_000
print(f"Execution time: {elapsed_us:.2f} us")
