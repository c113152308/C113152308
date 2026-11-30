from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)
DB_FILE = 'auction.db'

# 初始化資料庫：自動建立 auction.db 與商品資料表
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            price INTEGER NOT NULL,
            description TEXT,
            seller_name TEXT NOT NULL,
            contact TEXT NOT NULL,
            is_sold INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

# 首頁：顯示所有拍賣商品
@app.route('/')
def index():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM items ORDER BY id DESC")
    items = c.fetchall()
    conn.close()
    return render_template('index.html', items=items)

# 賣家投稿新商品
@app.route('/add', methods=['POST'])
def add_item():
    title = request.form['title']
    price = request.form['price']
    description = request.form['description']
    seller_name = request.form['seller_name']
    contact = request.form['contact']

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        "INSERT INTO items (title, price, description, seller_name, contact) VALUES (?, ?, ?, ?, ?)",
        (title, price, description, seller_name, contact)
    )
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

# 買家按下購買：標記為已售出並解鎖賣家聯絡方式
@app.route('/buy/<int:item_id>')
def buy_item(item_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE items SET is_sold = 1 WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)