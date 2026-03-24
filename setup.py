#!/usr/bin/env python3
"""
自來水公司專業報告製作智能團隊 - 跨平台安裝腳本
Water Company AI Team - Cross-Platform Setup Script

支援 macOS / Windows / Linux
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def print_banner():
    print("=" * 60)
    print("  自來水公司專業報告製作智能團隊")
    print("  Water Company AI Team - Setup")
    print("=" * 60)
    print()


def check_python_version():
    """檢查 Python 版本"""
    major, minor = sys.version_info[:2]
    print(f"[✓] Python 版本: {major}.{minor}.{sys.version_info[2]}")
    if major < 3 or (major == 3 and minor < 9):
        print("[✗] 需要 Python 3.9 以上版本")
        sys.exit(1)
    print()


def install_dependencies():
    """安裝 Python 套件依賴"""
    print("[*] 安裝 Python 套件依賴...")
    req_file = Path(__file__).parent / "requirements.txt"
    if not req_file.exists():
        print("[✗] 找不到 requirements.txt")
        return False

    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", str(req_file)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        print("[✓] 套件安裝完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[✗] 安裝失敗: {e}")
        print("    請手動執行: pip install -r requirements.txt")
        return False


def setup_env():
    """設定環境變數檔案"""
    project_dir = Path(__file__).parent
    env_file = project_dir / ".env"
    env_example = project_dir / ".env.example"

    if env_file.exists():
        print("[✓] .env 檔案已存在")
    elif env_example.exists():
        shutil.copy(env_example, env_file)
        print("[✓] 已從 .env.example 建立 .env 檔案")
        print("    ⚠ 請編輯 .env 填入實際的 API Key")
    else:
        print("[!] 找不到 .env.example，跳過環境變數設定")

    print()


def setup_directories():
    """確保必要目錄存在"""
    project_dir = Path(__file__).parent
    dirs = ["output", "knowledge"]
    for d in dirs:
        dir_path = project_dir / d
        dir_path.mkdir(exist_ok=True)
        print(f"[✓] 目錄已就緒: {d}/")
    print()


def run_verification():
    """執行快速驗證"""
    print("[*] 執行快速驗證...")
    try:
        project_dir = Path(__file__).parent
        result = subprocess.run(
            [sys.executable, "-c", """
import sys
sys.path.insert(0, '.')
from config.llm_config import AVAILABLE_MODELS, list_available_models
from config.knowledge_base import KnowledgeBase
from config.llm_client import LLMClient

models = list_available_models()
print(f'  可用模型數: {len(models)}')

kb = KnowledgeBase(custom_kb_dir='knowledge')
agents = kb.list_agents()
print(f'  知識庫 Agent 數: {len(agents)}')

from workflows.orchestrator import Orchestrator
print(f'  Orchestrator: OK')

print('[✓] 所有模組驗證通過')
"""],
            cwd=str(project_dir),
            capture_output=True,
            text=True,
        )
        print(result.stdout)
        if result.returncode != 0:
            print(f"[!] 驗證警告: {result.stderr}")
    except Exception as e:
        print(f"[!] 驗證失敗: {e}")


def print_next_steps():
    """顯示後續步驟"""
    print()
    print("=" * 60)
    print("  設定完成！後續步驟：")
    print("=" * 60)
    print()
    print("  1. 編輯 .env 填入 API Key（至少一個）：")
    print("     - MINIMAX_API_KEY  (預設使用)")
    print("     - OPENAI_API_KEY")
    print("     - ANTHROPIC_API_KEY")
    print("     - GEMINI_API_KEY")
    print("     - MOONSHOT_API_KEY")
    print()
    print("  2. 執行 Demo 驗證：")
    print("     python examples/demo_multi_llm.py")
    print()
    print("  3. 查看開發說明：")
    print("     DEV_NOTES.md")
    print()
    print("  4. 添加知識庫：")
    print("     將 .txt/.md 檔案放入 knowledge/ 目錄")
    print("     檔名格式: agent_001_描述.txt")
    print()


def main():
    print_banner()
    check_python_version()
    install_dependencies()
    setup_env()
    setup_directories()
    run_verification()
    print_next_steps()


if __name__ == "__main__":
    main()
