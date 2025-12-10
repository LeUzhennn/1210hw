資料爬蟲 + SQLite + Streamlit
範例網頁（HTML 版溫度）
https://www.cwa.gov.tw/V8/C/W/OBS_Temp.html

API 金鑰

CWA-1FFDDAEC-161F-46A3-BE71-93C32C52829F
教學使用的 JSON Dataset（F-A0010-001）
https://opendata.cwa.gov.tw/dataset/forecast/F-A0010-001

1️⃣ 下載中央氣象局 JSON 資料
使用上面 API，把 F-A0010-001 的 JSON 下載下來。

2️⃣ 解析資料：取出各地區的溫度

3️⃣ 設計 SQLite 資料庫（data.db）
資料庫名稱：data.db
資料表例如：
CREATE TABLE weather ( id INTEGER PRIMARY KEY AUTOINCREMENT, location TEXT, min_temp REAL, max_temp REAL, description TEXT );
4️⃣ 把解析後的資料「存進 SQLite3」
使用 Python：sqlite3
5️⃣ 建立一個本地 Streamlit App
顯示從 SQLite 讀出的資料表格。