-- 會員帳號資料表
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    display_name TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 二手拍賣商品資料表
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT '其他',
    price INTEGER NOT NULL,
    condition TEXT NOT NULL DEFAULT '九成新',
    description TEXT,
    seller_username TEXT NOT NULL,
    seller_name TEXT NOT NULL,
    contact TEXT NOT NULL,
    is_sold INTEGER DEFAULT 0,
    buyer_username TEXT DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);