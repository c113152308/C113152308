import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, 'auction.db')

CATEGORIES = ['全部', '3C電子', '課本書籍', '生活家電', '交通工具', '其他']

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    # 若為舊版資料表結構則自動重建以支援新欄位
    c.execute("PRAGMA table_info(items)")
    cols = [row[1] for row in c.fetchall()]
    if cols and 'category' not in cols:
        c.execute("DROP TABLE items")

    c.execute('''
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
        )
    ''')

    # 若資料表為空，自動寫入 6 筆校園二手示範商品
    c.execute("SELECT COUNT(*) FROM items")
    if c.fetchone()[0] == 0:
        sample_items = [
            ('Casio fx-991EX 工程計算機', '3C電子', 450, '九成新', '附原廠保護滑蓋，工數、電路學考試必備，按鍵與太陽能面板皆正常。', '林同學', 'LINE: lin_ee115', 0),
            ('資料庫系統概論（第7版 中文版）', '課本書籍', 380, '八成新', '書況良好無缺頁，內有少量期中考重點螢光筆標記，校內可面交。', '陳同學', 'LINE: chen_db88', 0),
            ('Logitech 羅技 G304 無線電競滑鼠', '3C電子', 650, '九成新', '去年購入少用，含原廠 USB 接收器與全新電池，連線穩定無連點。', '張同學', '電話: 0912-345-678', 0),
            ('大同 10人份不鏽鋼電鍋', '生活家電', 900, '七成新', '外宿生自煮神物，加熱與保溫功能正常，附內鍋、蒸架與量米杯。', '王同學', 'LINE: wang_dorm', 0),
            ('Raspberry Pi 4 Model B (4GB) 開發板', '3C電子', 1400, '九成新', '專題製作完畢售出，含散熱鋁殼、原廠電源線與 32GB 記憶卡。', '吳同學', 'LINE: wu_maker', 1),
            ('捷安特 Giant 通勤腳踏車', '交通工具', 1800, '七成新', '煞車皮與變速器剛保養調整過，適合校區代步，歡迎約時間試騎。', '黃同學', 'LINE: huang_bike', 0)
        ]
        c.executemany(
            "INSERT INTO items (title, category, price, condition, description, seller_name, contact, is_sold) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            sample_items
        )

    conn.commit()
    conn.close()

@app.route('/')
def index():
    keyword = request.args.get('q', '').strip()
    current_category = request.args.get('category', '全部')

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # 統計數據
    c.execute("SELECT COUNT(*) FROM items")
    total_count = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM items WHERE is_sold = 0")
    available_count = c.fetchone()[0]
    sold_count = total_count - available_count

    # 動態組合查詢條件
    query = "SELECT * FROM items WHERE 1=1"
    params = []
    if current_category and current_category != '全部':
        query += " AND category = ?"
        params.append(current_category)
    if keyword:
        query += " AND (title LIKE ? OR description LIKE ?)"
        params.extend([f'%{keyword}%', f'%{keyword}%'])
    query += " ORDER BY is_sold ASC, id DESC"

    c.execute(query, params)
    items = c.fetchall()
    conn.close()

    return render_template(
        'index.html',
        items=items,
        categories=CATEGORIES,
        current_category=current_category,
        keyword=keyword,
        total_count=total_count,
        available_count=available_count,
        sold_count=sold_count
    )

@app.route('/add', methods=['POST'])
def add_item():
    title = request.form['title']
    category = request.form['category']
    price = request.form['price']
    condition = request.form['condition']
    description = request.form['description']
    seller_name = request.form['seller_name']
    contact = request.form['contact']

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        "INSERT INTO items (title, category, price, condition, description, seller_name, contact) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (title, category, price, condition, description, seller_name, contact)
    )
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/buy/<int:item_id>')
def buy_item(item_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE items SET is_sold = 1 WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/delete/<int:item_id>')
def delete_item(item_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)