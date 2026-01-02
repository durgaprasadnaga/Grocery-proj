from flask import Flask, request, jsonify, send_from_directory, render_template
import sqlite3
import os
from datetime import datetime

app = Flask(__name__, static_folder='.', template_folder='.')

def get_db_connection():
    conn = sqlite3.connect('grocery_store.db')
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the products and sales tables if they don't exist."""
    conn = get_db_connection()
    conn.execute('''CREATE TABLE IF NOT EXISTS products (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        category TEXT,
                        price REAL NOT NULL,
                        stock INTEGER NOT NULL DEFAULT 0
                    )''')
    conn.execute('''CREATE TABLE IF NOT EXISTS sales (
                        sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        product_id INTEGER NOT NULL,
                        quantity INTEGER NOT NULL,
                        total_price REAL NOT NULL,
                        sale_date TEXT NOT NULL,
                        FOREIGN KEY(product_id) REFERENCES products(id)
                    )''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/products', methods=['GET'])
def get_products():
    conn = get_db_connection()
    products = conn.execute('SELECT * FROM products').fetchall()
    conn.close()
    return jsonify([dict(row) for row in products])

@app.route('/api/products', methods=['POST'])
def add_product():
    data = request.json
    conn = get_db_connection()
    conn.execute('INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)',
                 (data['name'], data['category'], data['price'], data['stock']))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'})

@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    data = request.json
    conn = get_db_connection()
    conn.execute('UPDATE products SET name=?, category=?, price=?, stock=? WHERE id=?',
                 (data['name'], data['category'], data['price'], data['stock'], product_id))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'})

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM products WHERE id=?', (product_id,))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'})

@app.route('/api/sell', methods=['POST'])
def sell_product():
    data = request.json
    name = data['name']
    qty = int(data['qty'])
    conn = get_db_connection()
    product = conn.execute('SELECT id, price, stock FROM products WHERE lower(name) LIKE ?', (f"%{name.lower()}%",)).fetchone()
    if not product:
        conn.close()
        return jsonify({'error': 'Product not found'}), 404
    if product['stock'] < qty:
        conn.close()
        return jsonify({'error': f'Only {product["stock"]} units available!'}), 400
    total = product['price'] * qty
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute('UPDATE products SET stock = stock - ? WHERE id = ?', (qty, product['id']))
    conn.execute('INSERT INTO sales (product_id, quantity, total_price, sale_date) VALUES (?, ?, ?, ?)',
                 (product['id'], qty, total, now))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success', 'total': total})

@app.route('/api/sales', methods=['GET'])
def get_sales():
    conn = get_db_connection()
    sales = conn.execute('''SELECT s.sale_id, p.name, s.quantity, s.total_price, s.sale_date
                            FROM sales s JOIN products p ON s.product_id = p.id
                            ORDER BY s.sale_date DESC''').fetchall()
    conn.close()
    return jsonify([dict(row) for row in sales])

if __name__ == '__main__':
    # initialize database tables and start the app
    init_db()
    app.run(debug=True)
