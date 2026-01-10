import cv2
import subprocess
import time
import sys

# =====================
# 設定（アホでも触れる）
# =====================
CONFIG = {
    "camera_index": 0,
    "th_active": 50000,     # Scoreがこれ超えたらACTIVE
    "cooldown_sec": 5.0,     # LLM連打防止
    "ollama_model": "tinyllama",
    "window_name": "BAKA VISION",
}

# =====================
# 状態（脳みそ）
# =====================
STATE = {
    "mode": "IDLE",
    "last_llm_time": 0.0,
}

# =====================
# カメラ関連
# =====================
def capture_frame(cap):
    ret, frame = cap.read()
    if not ret:
        return None
    return frame

def compute_score(frame, prev_gray):
    """
    前フレームとの差分から雑にスコア算出
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    if prev_gray is None:
        return 0, gray

    diff = cv2.absdiff(gray, prev_gray)
    score = int(diff.sum())
    return score, gray

# =====================
# 判定（Score一本勝負）
# =====================
def judge(score):
    if score > CONFIG["th_active"]:
        return "ACTIVE"
    return "IDLE"

# =====================
# LLM呼び出し（①方式：CLI直叩き）
# =====================
def call_llm(score):
    prompt = f"Motion detected. Score={score}. One short sentence."

    try:
        result = subprocess.run(
            [
                "ollama",
                "run",
                CONFIG["ollama_model"]
            ],
            input=prompt,
            text=True,
            capture_output=True,
            timeout=10,
        )
        if result.returncode != 0:
            print("[LLM ERROR]", result.stderr)
            return None

        return result.stdout.strip()

    except Exception as e:
        print("[LLM EXCEPTION]", e)
        return None


# =====================
# メイン
# =====================
def main():
    cap = cv2.VideoCapture(CONFIG["camera_index"])
    if not cap.isOpened():
        print("カメラ開けんかったわ")
        sys.exit(1)

    prev_gray = None

    print("BAKA VISION 起動。静かに世界を眺める。")
    print("qキーで終了。")

    while True:
        frame = capture_frame(cap)
        if frame is None:
            break

        score, gray = compute_score(frame, prev_gray)
        prev_gray = gray

        mode = judge(score)

        # 状態遷移ログ（うるさくしない）
        if mode != STATE["mode"]:
            STATE["mode"] = mode
            print(f"[STATE] -> {mode}")

        # 画面表示（落ち着いたUI）
        cv2.putText(
            frame,
            f"MODE: {STATE['mode']}  SCORE: {score}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 255, 0),
            2,
        )

        # ACTIVE時だけAIがボソッと喋る
        now = time.time()
        if (
            STATE["mode"] == "ACTIVE"
            and now - STATE["last_llm_time"] > CONFIG["cooldown_sec"]
        ):
            comment = call_llm(score)
            STATE["last_llm_time"] = now

            if comment:
                print(f"[AI] {comment}")
            else:
                print("[AI] ……（沈黙）")

        cv2.imshow(CONFIG["window_name"], frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("終了。世界は今日も平和だった。")

# =====================
# エントリポイント
# =====================
if __name__ == "__main__":
    main()
