import cv2

slots = [
    (50, 50, 100, 150),
    (200, 50, 100, 150),
    (350, 50, 100, 150)
]

def draw_slots(frame, detections):
    free_slots = len(slots)

    for (sx, sy, sw, sh) in slots:
        occupied = False

        for (x, y, w, h) in detections:
            if (x < sx+sw and x+w > sx and y < sy+sh and y+h > sy):
                occupied = True
                break

        color = (0,255,0)
        if occupied:
            color = (0,0,255)
            free_slots -= 1

        cv2.rectangle(frame,(sx,sy),(sx+sw,sy+sh),color,2)

    return free_slots
