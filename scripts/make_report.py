import subprocess
import sys
import json
import os
from datetime import datetime

# --- 路徑設定 ---
# 確保即使從不同地方執行此腳本，也能找到 huey_config
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# --- 依賴管理 ---
_dependencies_checked = False

def _install_dependencies():
    """檢查並安裝此腳本所需的依賴。"""
    global _dependencies_checked
    if _dependencies_checked:
        return

    print("--- (報告生成器) 開始檢查與安裝依賴 ---")
    # 此腳本目前只需要 pandas。ollama 是為未來 AI 分析預留的。
    requirements = ["pandas", "ollama", "huey"]
    try:
        import pandas
        import ollama
        import huey
        print("所有依賴均已安裝。")
    except ImportError:
        print("發現缺失的依賴，正在使用 uv 安裝...")
        # 使用 uv 來安裝，如果 uv 不存在，使用者需要先安裝它
        for req in requirements:
            try:
                # 使用 sys.executable 確保我們用的是當前 Python 環境的 uv
                subprocess.check_call([sys.executable, "-m", "uv", "pip", "install", req])
            except (subprocess.CalledProcessError, FileNotFoundError) as e:
                print(f"使用 uv 安裝 '{req}' 失敗: {e}")
                print("請確保您已安裝 'uv' (pip install uv)。")
                sys.exit(1)
        print("依賴安裝完成。")

    _dependencies_checked = True
    print("--- (報告生成器) 依賴處理完畢 ---")

_install_dependencies()

# --- 現在可以安全地匯入 ---
import pandas as pd
from huey_config import huey

# --- Huey 任務定義 ---
@huey.task()
def create_report(market_data_path):
    """
    一個 Huey 任務，用於讀取已抓取的市場數據，生成一份簡單的報告，
    並將其儲存為 JSON 檔案。
    :param market_data_path: 由 fetch_market_data 任務產生的資料檔案路徑
    """
    print(f"--- 開始執行 create_report 任務，來源: {market_data_path} ---")
    try:
        if not os.path.exists(market_data_path):
            print(f"錯誤：找不到輸入檔案 {market_data_path}")
            return None

        with open(market_data_path, 'r', encoding='utf-8') as f:
            market_data = json.load(f)

        report = {
            "report_generated_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "market_summary": []
        }

        print("正在處理市場數據...")
        for name, records in market_data.items():
            if not records:
                print(f"沒有 {name} 的數據可處理。")
                continue

            df = pd.DataFrame(records)
            df['Date'] = pd.to_datetime(df['Date'])
            latest = df.sort_values(by='Date', ascending=False).iloc[0]

            summary = {
                "name": name,
                "latest_date": latest['Date'].strftime('%Y-%m-%d'),
                "close": f"{latest['Close']:.2f}",
                "change": f"{latest['Close'] - latest['Open']:.2f}",
                "volume": f"{int(latest['Volume']):,}"
            }
            report["market_summary"].append(summary)
            print(f"已處理 {name} 的摘要。")

        output_path = 'data/final_report.json'
        print(f"準備將最終報告寫入 {output_path}...")
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=4)

        print(f"報告成功儲存至: {output_path}")
        return output_path

    except Exception as e:
        print(f"報告生成任務發生嚴重錯誤: {e}")
        return None
    finally:
        print("--- create_report 任務執行完畢 ---")

if __name__ == '__main__':
    # 為了能獨立測試此腳本，我們需要一個假的輸入檔案
    print("--- 正在獨立執行 make_report.py 以進行測試 ---")
    mock_data_path = 'data/market_data.json'
    if os.path.exists(mock_data_path):
        create_report(mock_data_path)
    else:
        print(f"錯誤：獨立測試需要 'data/market_data.json' 檔案存在。")
        print("請先執行 'fetch_data.py' 來生成此檔案。")
