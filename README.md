# 🛒 校園二手拍賣交易平台

軟體工程課程期中作業（NKUST 115-1），使用 **Python Flask** 與 **SQLite 關聯式資料庫**開發的線上二手拍賣與交易媒合平台。

## ✨ 核心功能
* **商品刊登（Create）：** 賣家可選擇商品分類、新舊程度，填寫價格與聯絡資訊並寫入 SQLite 資料庫。
* **多條件查詢與瀏覽（Read）：** 支援商品分類篩選（3C電子、課本書籍、生活家電、交通工具、其他）與關鍵字模糊搜尋，並即時統計總商品數與成交數。
* **隱私遮罩與購買解鎖（Update）：** 商品未售出前隱藏賣家聯絡方式；買家點擊「立即購買」確認後，資料庫狀態更新為已售出並自動解鎖賣家聯絡資訊。
* **商品下架管理（Delete）：** 支援將已刊登或誤植的商品自資料庫中移除。

## 📁 專案目錄結構
```text
C113152308/
├── app.py                # Flask 後端路由與 SQLite 資料庫操作邏輯
├── auction.db            # SQLite 資料庫檔案（內含預設測試商品資料）
├── requirements.txt      # Python 套件依賴清單
├── README.md             # 專案說明文件
├── database/
│   └── schema.sql        # 資料庫資料表結構定義檔
├── static/
│   ├── style.css         # 自訂 CSS 樣式與卡片動畫
│   └── script.js         # 前端購買與下架確認互動腳本
└── templates/
    └── index.html        # Jinja2 動態網頁前端模板
```

## 🗄️ 資料庫設計 (`items` 資料表)
| 欄位名稱 | 資料型態 | 說明 |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | 商品唯一編號（自動遞增） |
| `title` | TEXT | 商品名稱 |
| `category` | TEXT | 商品分類（3C電子 / 課本書籍 / 生活家電 / 交通工具 / 其他） |
| `price` | INTEGER | 商品價格（新台幣） |
| `condition` | TEXT | 商品新舊程度 |
| `description` | TEXT | 商品狀況描述 |
| `seller_name` | TEXT | 賣家稱呼 |
| `contact` | TEXT | 賣家聯絡方式（未售出前隱藏） |
| `is_sold` | INTEGER | 販售狀態（`0`：販售中 / `1`：已售出） |
| `created_at` | TIMESTAMP | 刊登建立時間 |

## 🚀 本機執行方式
1. 安裝所需套件：
   ```bash
   pip install -r requirements.txt
   ```
2. 啟動網站伺服器：
   ```bash
   python app.py
   ```
3. 開啟瀏覽器前往 `http://127.0.0.1:5000` 即可使用。