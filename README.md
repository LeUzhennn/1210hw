# CWA 天氣預報儀表板 (CWA Weather Forecast Dashboard)

這個專案是一個 Streamlit 應用程式，旨在以一個美觀且現代化的儀表板介面，顯示從中央氣象局 (CWA) 開放資料平台抓取的一週天氣預報。

## 專案功能

*   **自動每日更新**: 應用程式會在每天第一次被訪問時，自動從中央氣象局 API 下載最新的天氣預報資料。後續的訪問會使用快取資料，以加快載入速度。
*   **現代化 UI**: 參考 [CWA 官網](https://www.cwa.gov.tw/V8/C/W/OBS_Temp.html) 的風格，使用卡片式佈局和視覺化元素來呈現今日天氣概覽。
*   **互動式查詢**: 提供下拉式選單，讓使用者可以方便地查詢特定地區未來一週的詳細天氣預報。
*   **資料儲存**: 使用 SQLite (`data.db`) 在本地儲存天氣資料，由應用程式自動管理。

## API 金鑰與資料來源

*   **API 金鑰**: `CWA-1FFDDAEC-161F-46A3-BE71-93C32C52829F` (此金鑰已在 `streamlit_app.py` 中預設)。
*   **資料集 ID**: `F-A0010-001` (農業氣象一週預報)。
*   **資料來源**: [中央氣象局開放資料平台](https://opendata.cwa.gov.tw/)

## 如何執行專案

專案的設定與執行非常簡單。

### 1. 安裝必要的套件

建議在 Python 虛擬環境中執行。

```bash
# (可選) 創建並啟動虛擬環境
python -m venv .venv
# Windows: .venv\Scripts\activate | macOS/Linux: source .venv/bin/activate

# 安裝所有必要的 Python 套件
pip install -r requirements.txt
```

### 2. 啟動 Streamlit 應用程式

安裝完套件後，只需要執行以下單一指令即可啟動所有服務：

```bash
streamlit run streamlit_app.py
```

應用程式啟動後：
*   它會自動檢查是否需要抓取新資料。
*   它會自動建立並更新 `data.db` 資料庫。
*   它會在您的預設網頁瀏覽器中打開儀表板介面。

## 檔案結構

*   `streamlit_app.py`: **核心應用程式檔案**。包含資料抓取、解析、儲存，以及所有使用者介面的邏輯。
*   `requirements.txt`: 專案所需的 Python 依賴套件列表。
*   `data.db`: SQLite 資料庫文件。由 `streamlit_app.py` 自動生成與管理。
*   `README.md`: 本說明檔案。

---
