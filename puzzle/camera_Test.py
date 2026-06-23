# import cv2

# for i in range(5):
#     cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)

#     if cap.isOpened():
#         print(f"Camera found at index {i}")

#         while True:
#             ret, frame = cap.read()

#             if not ret:
#                 break

#             cv2.imshow(f"Camera {i}", frame)

#             if cv2.waitKey(1) & 0xFF == ord('q'):
#                 break

#         cap.release()
#         cv2.destroyAllWindows()
#         break

# else:
#     print("No camera found")


# import cv2

# cap = cv2.VideoCapture(0)

# print("Opened:", cap.isOpened())

# ret, frame = cap.read()

# print("Read:", ret)

# cap.release()

import cv2

img = cv2.imread(r"C:\Users\gound\OneDrive\Desktop\Projects\puzzle\cars\b.jpeg")

print(img)