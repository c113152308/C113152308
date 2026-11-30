import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'nkust_c113152308_auction_secret'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, 'auction.db')

CATEGORIES = ['全部', '3C電子', '課本書籍', '生活家電', '交通工具', '其他']

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    # 建立會員資料表
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            display_name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 若為舊版商品資料表結構則自動重建以支援買賣家帳號欄位
    c.execute("PRAGMA table_info(items)")
    cols = [row[1] for row in c.fetchall()]
    if cols and 'buyer_username' not in cols:
        c.execute("DROP TABLE items")

    c.execute('''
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
        )
    ''')

    # 自動建立預設測試帳號（帳號：demo / 密碼：1234）
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        c.execute(
            "INSERT INTO users (username, password_hash, display_name) VALUES (?, ?, ?)",
            ('demo', generate_password_hash('1234'), '測試買家同學')
        )

    # 若商品表為空，自動寫入 6 筆校園二手示範商品
    c.execute("SELECT COUNT(*) FROM items")
    if c.fetchone()[0] == 0:
        sample_items = [
            ('Casio fx-991EX 工程計算機', '3C電子', 450, '九成新', '附原廠保護滑蓋，工數、電路學考試必備，按鍵與太陽能面板皆正常。', 'lin_ee', '林同學', 'LINE: lin_ee115', 0, None),
            ('資料庫系統概論（第7版 中文版）', '課本書籍', 380, '八成新', '書況良好無缺頁，內有少量期中考重點螢光筆標記，校內可面交。', 'chen_db', '陳同學', 'LINE: chen_db88', 0, None),
            ('Logitech 羅技 G304 無線電競滑鼠', '3C電子', 650, '九成新', '去年購入少用，含原廠 USB 接收器與全新電池，連線穩定無連點。', 'zhang_pc', '張同學', '電話: 0912-345-678', 0, None),
            ('大同 10人份不鏽鋼電鍋', '生活家電', 900, '七成新', '外宿生自煮神物，加熱與保溫功能正常，附內鍋、蒸架與量米杯。', 'wang_dorm', '王同學', 'LINE: wang_dorm', 0, None),
            ('Raspberry Pi 4 Model B (4GB) 開發板', '3C電子', 1400, '九成新', '專題製作完畢售出，含散熱鋁殼、原廠電源線與 32GB 記憶卡。', 'wu_maker', '吳同學', 'LINE: wu_maker', 1, 'demo'),
            ('捷安特 Giant 通勤腳踏車', '交通工具', 1800, '七成新', '煞車皮與變速器剛保養調整過，適合校區代步，歡迎約時間試騎。', 'huang_bike', '黃同學', 'LINE: huang_bike', 0, None)
        ]
        c.executemany(
            """INSERT INTO items 
               (title, category, price, condition, description, seller_username, seller_name, contact, is_sold, buyer_username) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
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

    c.execute("SELECT COUNT(*) FROM items")
    total_count = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM items WHERE is_sold = 0")
    available_count = c.fetchone()[0]
    sold_count = total_count - available_count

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
        sold_count=sold_count,
        current_user=session.get('username'),
        display_name=session.get('display_name')
    )

@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        username = request.form['username'].strip()
        display_name = request.form['display_name'].strip()
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if not username or not display_name or not password:
            error = '所有欄位皆為必填'
        elif password != confirm_password:
            error = '兩次輸入的密碼不一致'
        else:
            conn = sqlite3.connect(DB_FILE)
            c = conn.cursor()
            try:
                c.execute(
                    "INSERT INTO users (username, password_hash, display_name) VALUES (?, ?, ?)",
                    (username, generate_password_hash(password), display_name)
                )
                conn.commit()
                session['username'] = username
                session['display_name'] = display_name
                conn.close()
                return redirect(url_for('index'))
            except sqlite3.IntegrityError:
                error = '此帳號名稱已被註冊，請換一個試試'
            finally:
                conn.close()

    return render_template('register.html', error=error)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = c.fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['username'] = user['username']
            session['display_name'] = user['display_name']
            return redirect(url_for('index'))
        else:
            error = '帳號或密碼錯誤'

    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/add', methods=['POST'])
def add_item():
    if 'username' not in session:
        return redirect(url_for('login'))

    title = request.form['title']
    category = request.form['category']
    price = request.form['price']
    condition = request.form['condition']
    description = request.form['description']
    contact = request.form['contact']

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        """INSERT INTO items 
           (title, category, price, condition, description, seller_username, seller_name, contact) 
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (title, category, price, condition, description, session['username'], session['display_name'], contact)
    )
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/buy/<int:item_id>')
def buy_item(item_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM items WHERE id = ?", (item_id,))
    item = c.fetchone()

    # 僅允許購買尚未售出且非本人刊登的商品
    if item and item['is_sold'] == 0 and item['seller_username'] != session['username']:
        c.execute(
            "UPDATE items SET is_sold = 1, buyer_username = ? WHERE id = ?",
            (session['username'], item_id)
        )
        conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/delete/<int:item_id>')
def delete_item(item_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # 僅允許原刊登賣家本人刪除
    c.execute("DELETE FROM items WHERE id = ? AND seller_username = ?", (item_id, session['username']))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

# 確保在本地執行或雲端 WSGI 載入時皆會自動初始化資料表
init_db()

if __name__ == '__main__':
    app.run(debug=True)