from huey import SqliteHuey

# 使用 SQLite 作為 Huey 的儲存後端。
huey = SqliteHuey(filename='data/huey_queue.db', immediate=False)

# --------------------------------------------------------------------------
# 關鍵修正:
# 在這裡匯入所有包含 @huey.task() 裝飾器的模組。
# 這樣，當 Huey consumer 啟動並讀取這個設定檔時，
# 它將會執行這些模組的頂層程式碼，從而將任務註冊到 task registry 中。
# --------------------------------------------------------------------------
import scripts.fetch_data
import scripts.make_report
