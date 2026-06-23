import cv2
import mediapipe as mp
import numpy as np
import random
import os

# ======================
# CATEGORY SELECTION
# ======================

categories = ["animals", "cars", "nature"]

print("\n====== HAND PUZZLE GAME ======\n")

for i, cat in enumerate(categories, 1):
    print(f"{i}. {cat}")

choice = int(input("\nChoose Category: "))
if choice < 1 or choice > len(categories):
    print("Invalid choice")
    exit()

selected_category = categories[choice - 1]

images = [
    f for f in os.listdir(selected_category)
    if f.lower().endswith((".jpg", ".jpeg", ".png"))
]

if len(images) == 0:
    print("No images found!")
    exit()

selected_image = random.choice(images)

IMAGE_PATH = os.path.abspath(
    os.path.join(selected_category, selected_image)
)

print("FULL PATH =", IMAGE_PATH)

print("\nSelected Category:", selected_category)
print("Selected Image:", selected_image)

# ======================
# SETTINGS
# ======================

BOARD_X = 170
BOARD_Y = 60

ROWS = 3
COLS = 3

# ======================
# LOAD IMAGE
# ======================

img_original = cv2.imread(IMAGE_PATH)
piece_w = 300 // COLS
piece_h = 300 // ROWS

pieces = []

if img_original is None:
    print("Could not load image:", IMAGE_PATH)
    exit()

img_original = cv2.resize(img_original, (300,300))

# ======================
# CREATE PIECES
# ======================

pieces = []

for r in range(ROWS):
    for c in range(COLS):

        piece = img_original[
            r * piece_h:(r + 1) * piece_h,
            c * piece_w:(c + 1) * piece_w
        ]

        side = random.choice(["left", "right"])

        if side == "left":
         spawn_x = random.randint(10, 120)
        else:
         spawn_x = random.randint(520, 540)

        spawn_y = random.randint(40, 380)

        pieces.append({
            "img": piece,
            "correct_x": BOARD_X + c * piece_w,
            "correct_y": BOARD_Y + r * piece_h,
            "x": spawn_x,
            "y": spawn_y,
            "locked": False
        })

# ======================
# HAND TRACKING
# ======================

mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mp_draw = mp.solutions.drawing_utils

# ======================
# CAMERA
# ======================

cap = cv2.VideoCapture(0)

print("Camera Opened:", cap.isOpened())

if not cap.isOpened():
    print("Failed to open camera")
    exit()



selected_piece = None
pinching = False

# ======================
# MAIN LOOP
# ======================

while True:

    success, frame = cap.read()
    h, w, _ = frame.shape

    if not success:
        break

    frame = cv2.flip(frame,1)

    h,w,_ = frame.shape

    rgb = cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)

    results = hands.process(rgb)

    cursor_x = 0
    cursor_y = 0

    # ======================
    # DRAW BOARD
    # ======================

    cv2.rectangle(
        frame,
        (BOARD_X,BOARD_Y),
        (BOARD_X+300,BOARD_Y+300),
        (255,255,255),
        2
    )

    # ======================
    # HAND DETECTION
    # ======================

    if results.multi_hand_landmarks:

        hand = results.multi_hand_landmarks[0]

        mp_draw.draw_landmarks(
            frame,
            hand,
            mp_hands.HAND_CONNECTIONS
        )

        index_tip = hand.landmark[8]
        thumb_tip = hand.landmark[4]

        cursor_x = int(index_tip.x*w)
        cursor_y = int(index_tip.y*h)

        cv2.circle(
            frame,
            (cursor_x,cursor_y),
            12,
            (0,255,0),
            -1
        )

        distance = np.sqrt(
            (index_tip.x-thumb_tip.x)**2 +
            (index_tip.y-thumb_tip.y)**2
        )

        pinch = distance < 0.04

        # PICK PIECE
        if pinch and not pinching:

            for piece in reversed(pieces):

                if piece["locked"]:
                    continue

                if (piece["x"] <= cursor_x <= piece["x"]+piece_w and
                    piece["y"] <= cursor_y <= piece["y"]+piece_h):

                    selected_piece = piece
                    break

        pinching = pinch

    # ======================
    # MOVE PIECE
    # ======================

    if selected_piece and pinching:

        selected_piece["x"] = cursor_x - piece_w//2
        selected_piece["y"] = cursor_y - piece_h//2

    # ======================
    # DROP PIECE
    # ======================

    if selected_piece and not pinching:

        if abs(selected_piece["x"] -
               selected_piece["correct_x"]) < 30 and \
           abs(selected_piece["y"] -
               selected_piece["correct_y"]) < 30:

            selected_piece["x"] = selected_piece["correct_x"]
            selected_piece["y"] = selected_piece["correct_y"]

            selected_piece["locked"] = True

        selected_piece = None

    # ======================
    # DRAW PIECES
    # ======================

    for piece in pieces:

        x = piece["x"]
        y = piece["y"]

        if x < 0 or y < 0:
            continue

        if x + piece_w > w:
            continue

        if y + piece_h > h:
            continue

        frame[y:y+piece_h, x:x+piece_w] = piece["img"]

    # ======================
    # WIN CHECK
    # ======================

    solved = all(p["locked"] for p in pieces)

    if solved:

        cv2.putText(
            frame,
            "PUZZLE SOLVED!",
            (180, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.2,
            (0, 255, 0),
            3
        )

    cv2.putText(
        frame,
        "Pinch Thumb + Index = Pick Piece",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )

    cv2.imshow("Hand Jigsaw Puzzle", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('q'):
        break

# ======================
# CLEANUP
# ======================

cap.release()
cv2.destroyAllWindows()