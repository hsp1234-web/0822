import yfinance as yf
import pandas as pd

print("--- 開始 yfinance 最小化測試 ---")

try:
    # 嘗試抓取單一股票的數據
    ticker = "AAPL"
    print(f"正在嘗試抓取 {ticker} 的數據...")
    data = yf.download(ticker, period="5d")

    if not data.empty:
        print(f"成功抓取到 {len(data)} 筆數據。")
        print("以下是前幾筆資料：")
        print(data.head())
    else:
        print("抓取成功，但未返回任何數據。")

except Exception as e:
    print(f"測試過程中發生嚴重錯誤: {e}")

finally:
    print("--- yfinance 最小化測試結束 ---")
