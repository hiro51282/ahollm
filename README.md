# ahollm
# アホ検知カメラ（仮）

## 動作環境
- Python 3.10 以上
- Webカメラ

## セットアップ
```bash
pip install opencv-python pillow numpy

```

## プロジェクト構成

```
ahollm/
├── src/              # ソースコード
│   └── main.py       # メインモジュール
├── tests/            # テストコード
│   └── test_main.py  # テスト
├── docs/             # ドキュメント
├── requirements.txt  # 依存パッケージ一覧
├── pyproject.toml    # プロジェクト設定
└── README.md         # このファイル
```

## セットアップ

### 要件
- Python 3.8以上

### インストール

1. リポジトリをクローン:
```bash
cd /home/pi/Documents/ahollm
```

2. 仮想環境を作成（推奨）:
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# または
venv\Scripts\activate  # Windows
```

3. 依存パッケージをインストール:
```bash
pip install -r requirements.txt
```

## 使用方法

### メインプログラムの実行

```bash
python src/main.py
```

### テストの実行

```bash
python tests/test_main.py
```

または pytest を使用する場合:
```bash
pip install pytest
pytest tests/
```

## 開発

### 開発用パッケージのインストール

```bash
pip install -e ".[dev]"
```

### コード品質チェック

```bash
# Linting
flake8 src/ tests/

# Type checking
mypy src/

# Code formatting
black src/ tests/
```

## ライセンス

MIT License
