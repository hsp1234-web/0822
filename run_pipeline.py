import sys
import os

# 將專案根目錄添加到 Python 的模組搜索路徑中
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# 匯入我們在 scripts/fetch_data.py 中定義的任務
# 注意：我們只需要匯入它，Huey 會自動註冊
try:
    from scripts.fetch_data import fetch_market_data
except ImportError as e:
    print(f"無法匯入任務，請檢查 scripts/fetch_data.py 是否有誤: {e}")
    sys.exit(1)

def main():
    """
    這個主函數是我們整個工作流的起點。
    它將第一個任務放入 Huey 佇列中。
    """
    print("--- 啟動數據抓取工作流 ---")

    # 使用 .call() 來將任務放入佇列。
    # 這是 Huey 3.x 的推薦做法，取代了舊的 .queue()
    # 我們傳遞一個空的元組作為參數，因為我們的任務不需要任何參數。
    result = fetch_market_data()

    print("已成功將 'fetch_market_data' 任務放入佇列。")
    print(f"任務 ID: {result.id}")
    print("請啟動 Huey consumer 來執行此任務。")

if __name__ == "__main__":
    main()
