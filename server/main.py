import subprocess
import sys
import json
import os

# --- 依賴管理 ---
def _install_server_dependencies():
    """安裝運行 FastAPI 伺服器所需的依賴。"""
    print("--- (伺服器) 開始檢查與安裝依賴 ---")
    # FastAPI 本身會包含 uvicorn 作為標準安裝的一部分
    requirements = ["fastapi[all]"] # [all] 包含 uvicorn 和其他常用工具
    try:
        import fastapi
        import uvicorn
        print("所有伺服器依賴均已安裝。")
    except ImportError:
        print("發現缺失的伺服器依賴，正在使用 uv 安裝...")
        for req in requirements:
            try:
                subprocess.check_call([sys.executable, "-m", "uv", "pip", "install", req])
            except (subprocess.CalledProcessError, FileNotFoundError) as e:
                print(f"使用 uv 安裝 '{req}' 失敗: {e}")
                sys.exit(1)
        print("伺服器依賴安裝完成。")

_install_server_dependencies()

# --- 現在可以安全地匯入 ---
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

# --- FastAPI 應用程式實例 ---
app = FastAPI(
    title="每日市場報告 API",
    description="一個提供每日市場數據與分析報告的簡單 API。",
    version="1.0.0"
)

# --- 資料路徑設定 ---
# 使用相對路徑，從 main.py 的位置指向 data 資料夾
DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
REPORT_FILE_PATH = os.path.join(DATA_DIR, 'final_report.json')

# --- 資料夾路徑設定 ---
STATIC_DIR = os.path.join(os.path.dirname(__file__), 'static')

# --- 掛載靜態檔案 ---
# 這將讓我們可以透過 /static/... 的路徑訪問 static 資料夾中的檔案
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# --- API 端點定義 ---

@app.get("/", response_class=FileResponse, tags=["General"])
async def read_index():
    """
    根目錄端點，提供我們的主要 HTML 頁面。
    """
    return os.path.join(STATIC_DIR, "index.html")

@app.get("/api/daily_report", tags=["Reports"])
async def get_daily_report():
    """
    獲取最新的每日市場報告。

    此端點會讀取由後端工作流生成的 `final_report.json` 檔案，
    並將其內容作為 JSON 回應傳回。
    """
    print(f"正在嘗試讀取報告檔案: {REPORT_FILE_PATH}")

    if not os.path.exists(REPORT_FILE_PATH):
        print("錯誤：報告檔案不存在。")
        raise HTTPException(
            status_code=404,
            detail="今日報告尚未生成或檔案不存在。請確認後端工作流是否已成功執行。"
        )

    try:
        with open(REPORT_FILE_PATH, 'r', encoding='utf-8') as f:
            report_data = json.load(f)

        print("成功讀取並回傳報告。")
        # 使用 JSONResponse 以確保正確的 Content-Type header
        return JSONResponse(content=report_data)

    except json.JSONDecodeError:
        print("錯誤：報告檔案格式不正確，無法解析為 JSON。")
        raise HTTPException(
            status_code=500,
            detail="報告檔案已損毀或格式不正確。"
        )
    except Exception as e:
        print(f"讀取報告時發生未知錯誤: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"讀取報告時發生內部伺服器錯誤: {str(e)}"
        )

# --- 若要直接執行此伺服器以進行測試 ---
if __name__ == "__main__":
    # 這段程式碼在直接執行 `python server/main.py` 時會被呼叫
    # 它會先觸發依賴安裝，然後啟動伺服器
    print("準備啟動 uvicorn 伺服器...")
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True, app_dir=os.path.dirname(__file__))
