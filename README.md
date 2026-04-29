# OASIS 実験環境構築手順書

1.1. **Python 3.11 の導入**
OASISは Python 3.10 以上 3.12 未満の動作環境を必要とするため、Ubuntu標準のバージョンが 3.12 以降の場合は 3.11 を導入します。
```bash
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update
sudo apt install python3.11 python3.11-venv -y
```

1.2. **仮想環境の作成と有効化**
システム全体の環境に影響を与えないよう、専用の仮想環境を作成して有効化します。
```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

1.3. **必須パッケージの導入**
仮想環境内で、シミュレーター本体（camel-oasis）と推論エンジンの vLLM、およびモデル取得用のツールを導入します。
```bash
pip install --upgrade pip
pip install camel-oasis vllm huggingface_hub
```

1.4. **言語モデルの準備**
Hugging Face から Qwen3.5-4B モデルをローカルのディレクトリに保存します。
```bash
mkdir -p ./models/Qwen3.5-4B
python3 -m huggingface_hub.commands.huggingface_cli download --resume-download "Qwen/Qwen3.5-4B" \
  --local-dir "./models/Qwen3.5-4B" \
  --local-dir-use-symlinks False
```

1.5. **vLLM サーバーの起動**
導入したモデルを API 形式で利用できるように、推論サーバーを立ち上げます。
```bash
vllm serve ./models/Qwen3.5-4B --host 0.0.0.0 --port 8000 \
  --served-model-name 'qwen-3.5' \
  --enable-auto-tool-choice \
  --tool-call-parser hermes
```
※サーバーを起動したターミナルはそのまま維持し、実験の実行は別のターミナルで行ってください。