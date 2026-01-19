import requests
import os
import time

BOT_TOKEN = "8423352351:AAEiYCZ7G77qNIkMfWzw0QUrKe_-YukXxd8"
CHAT_ID = ["8320424625" , "1091192186"]

def send_snapshot(frame, reason):
    os.makedirs("snapshots", exist_ok=True)
    path = f"snapshots/crash_{int(time.time())}.jpg"

    import cv2
    cv2.imwrite(path, frame)

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"

    for chat in CHAT_ID:

      with open(path, "rb") as img:
         requests.post(
            url,
            data={
                "chat_id": CHAT_ID,
                "caption": f" CRASH DETECTED\n{reason}"
            },
            files={"photo": img}
        )

def send_video(video_path, reason):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"

    with open(video_path, "rb") as video:
        requests.post(
            url,
            data={
                "chat_id": CHAT_ID,
                "caption": f"🎥 Crash Video\n{reason}"
            },
            files={"video": video}
        )


