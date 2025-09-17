import cv2
import numpy as np
import win32api
import win32con
import ctypes

user32 = ctypes.windll.user32
screen_width = user32.GetSystemMetrics(0)
screen_height = user32.GetSystemMetrics(1)

width = 360
height = 360

W_ratio = round(screen_width/width)
H_ratio = round(screen_height/height)

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)


kernel = np.ones((5, 5), np.uint8)
old_x = 0
old_y = 0
while True:
    ret, frame = cap.read()
    if not ret:
        break

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    mask1 = cv2.inRange(hsv, (0, 180, 80), (8, 255, 255))
    mask2 = cv2.inRange(hsv, (172, 180, 80), (180, 255, 255))
    mask = cv2.add(mask1, mask2)
    mask = np.fliplr(mask)

    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    y_positions, x_positions = np.where(mask == 255)

    if len(x_positions) > 0:
        avg_x = round(x_positions.mean())
        avg_y = round(y_positions.mean())
        mask[avg_y, avg_x] = 120
        if old_x == avg_x and old_y == avg_y:
            pass
        else:
            win32api.SetCursorPos((avg_x * W_ratio, avg_y * H_ratio))
            old_x = avg_x
            old_y = avg_y
        for i in range(1, 4):
            mask[avg_y, avg_x+i] = 120
            mask[avg_y+i, avg_x] = 120
            mask[avg_y-i, avg_x] = 120
            mask[avg_y, avg_x-i] = 120

    cv2.imshow("Frame", frame)
    cv2.imshow("Mask", mask)

    if cv2.waitKey(1) == 27:  # ESC
        break

cap.release()
cv2.destroyAllWindows()
