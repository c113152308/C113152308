-- 二手拍賣交易平台資料庫結構 (SQLite)
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT '其他',
    price INTEGER NOT NULL,
    condition TEXT NOT NULL DEFAULT '九成新',
    description TEXT,
    seller_name TEXT NOT NULL,
    contact TEXT NOT NULL,
    is_sold INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);