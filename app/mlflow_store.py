"""第8回のMLflow保存先。Windowsの実行中DBをOneDriveの外に置く。"""

import argparse
import os
import subprocess
import sys
from pathlib import Path


def storage_dir() -> Path:
    """個別指定を優先し、Windowsではユーザーのローカルデータ領域を使う。"""
    override = os.getenv("AIE_MLFLOW_DIR")
    if override:
        return Path(override).expanduser().resolve()
    if sys.platform == "win32":
        local = os.getenv("LOCALAPPDATA")
        base = Path(local) if local else Path.home() / "AppData" / "Local"
        return (base / "aie2026" / "lecture08" / "mlflow").resolve()
    return Path(__file__).resolve().parent.parent / ".cache" / "mlflow"


def tracking_uri(directory: Path) -> str:
    # SQLAlchemyのSQLite URLはWindowsでもスラッシュ区切りにする。
    return "sqlite:///" + (directory / "mlflow.db").as_posix()


def main() -> int:
    """ゲートと同じ保存先でローカルのMLflow画面を起動する。"""
    parser = argparse.ArgumentParser(description="第8回MLflowのローカル画面")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    directory = storage_dir()
    directory.mkdir(parents=True, exist_ok=True)
    print(f"MLflow保存先: {directory}", flush=True)
    return subprocess.call([
        sys.executable, "-m", "mlflow", "server",
        "--backend-store-uri", tracking_uri(directory),
        "--default-artifact-root", (directory / "artifacts").as_uri(),
        "--host", "127.0.0.1", "--port", str(args.port),
    ])


if __name__ == "__main__":
    raise SystemExit(main())
