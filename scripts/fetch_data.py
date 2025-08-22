import subprocess
import sys
import json
import os
from datetime import datetime, timedelta

# --- 路徑設定 ---
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# --- 依賴管理 ---
_dependencies_checked = False

def _install_dependencies():
    """一個更簡單、更直接的依賴安裝邏輯。"""
    global _dependencies_checked
    if _dependencies_checked:
        return

    print("--- (數據抓取器) 開始檢查與安裝依賴 ---")
    requirements = ["yfinance", "pandas", "huey"]
    try:
        import pandas
        import yfinance
        import huey
        print("所有依賴均已安裝。")
    except ImportError:
        print("發現缺失的依賴，正在使用 uv 安裝...")
        for req in requirements:
            try:
                subprocess.check_call([sys.executable, "-m", "uv", "pip", "install", req])
            except (subprocess.CalledProcessError, FileNotFoundError) as e:
                print(f"安裝 '{req}' 失敗: {e}")
                sys.exit(1)
        print("依賴安裝完成。")

    _dependencies_checked = True
    print("--- (數據抓取器) 依賴處理完畢 ---")

_install_dependencies()

# --- 現在可以安全地匯入 ---
import pandas as pd
import yfinance as yf
from huey_config import huey
# 匯入我們要串接的下一個任務
from scripts.make_report import create_report

# --- Huey 任務定義 ---
os.makedirs('data', exist_ok=True)

@huey.task()
def fetch_market_data():
    """
    一個 Huey 任務，用於抓取市場數據，儲存為 JSON 檔案，
    並觸發下一個報告生成任務。
    """
    print("--- 開始執行 fetch_market_data 任務 ---")
    try:
        tickers = {
            "S&P 500": "^GSPC",
            "Nasdaq": "^IXIC",
            "TSMC": "2330.TW"
        }
        end_date = datetime.now()
        start_date = end_date - timedelta(days=10)
        all_data = {}

        print(f"查詢區間: {start_date.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')}")

        for name, ticker in tickers.items():
            print(f"準備抓取 {name} ({ticker})...")
            data = yf.download(ticker, start=start_date, end=end_date, progress=False)
            print(f"抓取 {name} 完成。資料筆數: {len(data)}")

            if data.empty:
                print(f"警告：未抓取到 {name} 的數據。")
                continue

            data.reset_index(inplace=True)

            # 修正：yfinance 回傳的是 MultiIndex 欄位，我們需要將其簡化
            # 例如，將 ('Close', '^GSPC') 轉換為 'Close'
            data.columns = [col[0] for col in data.columns]

            data['Date'] = data['Date'].dt.strftime('%Y-%m-%d')

            all_data[name] = data.to_dict(orient='records')

        output_path = 'data/market_data.json'
        print(f"準備將數據寫入 {output_path}...")
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, ensure_ascii=False, indent=4)
        print(f"數據成功儲存至: {output_path}")

        # ** 任務串接的關鍵 **
        # 在任務的結尾，呼叫下一個任務。Huey 會自動將其視為管線。
        # ** 任務串接的關鍵 **
        # 在任務的結尾，呼叫下一個任務。Huey 會自動將其視為管線。
        print(f"--- 數據抓取完畢，準備觸發報告生成任務 ---")
        create_report(output_path)
        return output_path

    except Exception as e:
        print(f"數據抓取任務發生嚴重錯誤: {e}")
        return None
    finally:
        print("--- fetch_market_data 任務執行完畢 ---")

if __name__ == '__main__':
    print("--- 正在獨立執行 fetch_data.py 以進行測試 ---")
    # 直接呼叫會將任務放入佇列
    fetch_market_data()
    print("--- 測試任務已放入佇列，請啟動 Huey consumer 來執行。 ---")
