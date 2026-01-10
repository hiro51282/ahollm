# BAKA VISION + Ollama (Raspberry Pi 想定)

カメラ映像の差分から「動き」を検出し、
**何かあった時だけ LLM に一言コメントさせる** 実験用プロジェクト。

> 常駐させない / いつでも分離・削除できる / ブラックボックスを作らない

この README は **あとで自分が見ても迷わない** ことを最優先に書いています。

---

## 全体構成

* OpenCV：カメラ入力 & 画像処理
* NumPy：OpenCV内部計算・配列処理で使用
* Pillow（PIL）：画像処理系依存（OpenCVと併用されがち）
* Ollama：ローカルLLM実行（※常駐は任意）
* Python subprocess：LLMを「外部プロセス」として叩く

**思想：**

* systemd 不使用
* `ollama serve` は手動起動
* いつでも全部消せる

---

## 動作環境（想定）

* Raspberry Pi 5（RAM 4GB以上推奨だがギリギリ）
* Raspberry Pi OS / Debian系Linux
* Python 3.9+
* USBカメラ / Pi Camera

---

## Python 依存関係（重要）

このコードは **importされているものは全て必要** です。

### 使用ライブラリ

* opencv-python
* numpy
* pillow

### インストール

```bash
python3 -m venv .venv
source .venv/bin/activate

sudo apt update
sudo apt install -y python3-opencv python3-numpy
```

### import確認（デバッグ用）

```bash
python - << 'EOF'
import cv2
import numpy
from PIL import Image
print("OK")
EOF
```

---

## Ollama（LLM実行基盤）

### インストール（tarball想定）

※ パッケージ管理には入れない方針

```bash
curl -L https://ollama.com/download/ollama-linux-arm64.tgz -o ollama.tgz
tar -xzf ollama.tgz

# 任意の場所へ
mv ollama ~/local/ollama
export PATH="$HOME/local/ollama:$PATH"
```

### 起動

```bash
ollama serve
```

> ※ **自動起動しない**。必要なときだけ立てる。

### モデル取得

```bash
ollama pull tinyllm
```

* これは **GitHub の pull 的なイメージでOK**
* ローカルにモデルをダウンロードするだけ

### モデル削除

```bash
ollama rm tinyllm
```

### Ollama停止

```bash
Ctrl + C
```

### Ollama完全削除

```bash
rm -rf ~/local/ollama
rm -rf ~/.ollama
```

---

## ⚠ メモリ注意（重要）

Raspberry Pi 4GB 構成では：

* `llama3` → ❌ **メモリ不足**
* `tinyllm` / 軽量モデル → ✅ 動作可

エラー例：

```
model requires more system memory (4.6 GiB) than is available (4.2 GiB)
```

→ **素直に軽いモデルを使う**

---

## 実行方法

```bash
source .venv/bin/activate
python main.py
```

* `q` キーで終了
* 動きが大きい時だけ LLM を呼ぶ
* クールダウンあり（連打防止）

---

## 実装思想（大事）

* LLMは **ライブラリとして組み込まない**
* subprocess で完全分離
* 壊れたら LLM を消せばいい
* Python 側はただのカメラ + 状態機械

> 「AIを組み込む」ではなく
> 「AIを**叩いてるだけ**」

---

## トラブルシュート

### 英語・多言語で意味不明な返答をする

* モデル仕様
* プロンプトが短すぎる
* 学習言語が混在

→ **仕様です**（気にしない）

### LLMが沈黙する

* Ollamaが落ちている
* モデル未pull
* タイムアウト

---

## 今後の拡張（メモ）

* 状態ログをJSONで保存
* フレーム保存（ACTIVE時のみ）
* LLMを「評価者」ではなく「記録係」にする

---

## 最後に

これは真面目なプロダクトではない。

**「アホな構成だが、壊れない」**

それが一番強い。
