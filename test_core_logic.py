import os
import sys

print("--- 核心邏輯測試腳本 ---")

# --- 路徑設定，確保能找到我們的模組 ---
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

try:
    print("1. 正在匯入核心任務函式...")
    from scripts.fetch_data import fetch_market_data
    from scripts.make_report import create_report
    print("   匯入成功。")
except ImportError as e:
    print(f"   匯入失敗，請檢查您的檔案結構: {e}")
    sys.exit(1)

def main():
    """
    直接依序執行我們的核心邏輯，不透過 Huey。
    """
    print("\n2. 開始執行第一步：數據抓取...")
    # 使用 .func() 直接執行函式邏輯
    market_data_path = fetch_market_data.func()

    if not market_data_path or not os.path.exists(market_data_path):
        print("   第一步失敗：未能成功生成 market_data.json。")
        return

    print(f"   第一步成功，產出檔案: {market_data_path}")

    print("\n3. 開始執行第二步：報告生成...")
    # 將第一步的產出，作為第二步的輸入
    final_report_path = create_report.func(market_data_path)

    if not final_report_path or not os.path.exists(final_report_path):
        print("   第二步失敗：未能成功生成 final_report.json。")
        return

    print(f"   第二步成功，產出檔案: {final_report_path}")

    print("\n--- 核心邏輯測試成功！---")
    print("這證明 fetch_data 和 create_report 兩個函式本身的功能是正常的。")

if __name__ == "__main__":
    # 執行前先清理舊的數據，確保測試的準確性
    print("\n[*] 正在清理舊的數據檔案...")
    if os.path.exists("data/market_data.json"):
        os.remove("data/market_data.json")
    if os.path.exists("data/final_report.json"):
        os.remove("data/final_report.json")
    print("[*] 清理完畢。")

    main()
