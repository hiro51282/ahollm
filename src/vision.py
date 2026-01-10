import cv2
import numpy as np
import random
import time
from PIL import Image, ImageDraw, ImageFont

# ==========================
# 設定
# ==========================
CONFIG = {
    "bin_threshold": 25,
    "display_size": (640, 360),
    "font_path": "/usr/share/fonts/truetype/ipafont/ipag.ttf",
    "font_size_idle": 24,
    "font_size_active": 40,
}

TH_MAYBE  = 1_500_000
TH_ACTIVE = 5_000_000

IDLE_TALK_RATE  = 0.02
MAYBE_TALK_RATE = 0.3
LIE_RATE = 0.05

LLM_CALL_INTERVAL = 2.5  # 秒（毎フレーム呼ばない）

# ==========================
# テキスト
# ==========================
TEXT_IDLE = ["……", "ｽﾝ"]
TEXT_MAYBE = ["……？", "ん？"]
TEXT_ACTIVE = [
    "うわああああああ！！",
    "いる！！！！！！！",
    "無理！！！！！！！"
]

# ==========================
# 疑似LLM（核心）
# ==========================
LLM_THOUGHTS = {
    "IDLE": [
        "特に異常は観測されていません。",
        "現時点では判断材料が不足しています。",
        "環境は安定していると推測されます。"
    ],
    "MAYBE": [
        "微小な変化が検出された可能性があります。",
        "ノイズとの区別が困難です。",
        "追加観測が望まれます。"
    ],
    "ACTIVE": [
        "明確な変化が発生した可能性があります。",
        "過去の状態との差分が顕著です。",
        "注意が必要な事象と考えられます。"
    ]
}

def pseudo_llm_think(mode, score):
    """
    LLMっぽいが、何の意味もない。
    後でここを本物のローカルLLMに差し替える。
    """
    base = random.choice(LLM_THOUGHTS[mode])
    return f"[AI考察] {base} (score={score})"

# ==========================
# カメラ・差分
# ==========================
def capture_frame(cap):
    ret, frame = cap.read()
    if not ret:
        raise RuntimeError("フレーム取得失敗")
    return frame

def compute_diff(frame, prev_gray):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    diff = cv2.absdiff(prev_gray, gray)
    _, diff_bin = cv2.threshold(
        diff, CONFIG["bin_threshold"], 255, cv2.THRESH_BINARY
    )
    score = int(np.sum(diff))
    return diff_bin, score, gray

# ==========================
# アホ判定
# ==========================
def baka_judge(score):
    if score < TH_MAYBE and random.random() < LIE_RATE:
        return "ACTIVE", True

    if score >= TH_ACTIVE:
        return "ACTIVE", False
    elif score >= TH_MAYBE:
        return "MAYBE", False
    else:
        return "IDLE", False

def choose_text(mode):
    if mode == "ACTIVE":
        return random.choice(TEXT_ACTIVE)
    elif mode == "MAYBE":
        return random.choice(TEXT_MAYBE) if random.random() < MAYBE_TALK_RATE else ""
    else:
        return random.choice(TEXT_IDLE) if random.random() < IDLE_TALK_RATE else ""

# ==========================
# 描画
# ==========================
def draw_text(diff_bin, main_text, llm_text, mode):
    pil_img = Image.fromarray(cv2.cvtColor(diff_bin, cv2.COLOR_GRAY2RGB))
    draw = ImageDraw.Draw(pil_img)

    # メイン文字
    if main_text:
        font_size = (
            CONFIG["font_size_active"]
            if mode == "ACTIVE"
            else CONFIG["font_size_idle"]
        )
        font = ImageFont.truetype(CONFIG["font_path"], font_size)
        x = 10 + (random.randint(-8, 8) if mode == "ACTIVE" else 0)
        y = 30 + (random.randint(-8, 8) if mode == "ACTIVE" else 0)
        draw.text((x, y), main_text, font=font, fill=(255, 255, 255))

    # LLM文字（小さく右下）
    if llm_text:
        font_llm = ImageFont.truetype(CONFIG["font_path"], 30)
        draw.text((10, 300), llm_text, font=font_llm, fill=(180, 180, 180))

    return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

def show_frames(frame, diff):
    frame = cv2.resize(frame, CONFIG["display_size"])
    diff  = cv2.resize(diff, CONFIG["display_size"])
    cv2.imshow("cam", frame)
    cv2.imshow("diff_bin", diff)

# ==========================
# main
# ==========================
def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("カメラ開けん")
        return

    frame = capture_frame(cap)
    prev_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    last_llm_time = 0
    llm_text = ""

    print("👁️ アホな目 + 疑似AI 起動（qで終了）")

    while True:
        frame = capture_frame(cap)
        diff_bin, score, gray = compute_diff(frame, prev_gray)

        mode, is_lie = baka_judge(score)
        main_text = choose_text(mode)

        # LLMはたまにしか考えない
        now = time.time()
        if now - last_llm_time > LLM_CALL_INTERVAL:
            llm_text = pseudo_llm_think(mode, score)
            last_llm_time = now

        display = draw_text(diff_bin, main_text, llm_text, mode)
        show_frames(frame, display)

        prev_gray = gray

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("終了")

if __name__ == "__main__":
    main()
