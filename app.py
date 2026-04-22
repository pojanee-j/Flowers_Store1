import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

db_path = os.path.join(os.getcwd(), 'flowers_store.db')

def get_db():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )''')
        conn.execute('''CREATE TABLE IF NOT EXISTS flowers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL,
            category_id INTEGER,
            image_url TEXT,
            FOREIGN KEY (category_id) REFERENCES categories (id)
        )''')
        conn.execute('''CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            flower_id INTEGER,
            image_url TEXT NOT NULL,
            FOREIGN KEY (flower_id) REFERENCES flowers (id)
        )''')
        # Insert sample data if empty
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM categories')
        if cursor.fetchone()[0] == 0:
            conn.execute("INSERT INTO categories (name) VALUES ('ดอกไม้สด'), ('ดอกไม้แห้ง'), ('ของตกแต่ง')")
        cursor.execute('SELECT COUNT(*) FROM flowers')
        if cursor.fetchone()[0] == 0:
            conn.execute("INSERT INTO flowers (name, description, price, category_id, image_url) VALUES ('กุหลาบแดง', 'ดอกกุหลาบสีแดงสด', 50.0, 1, 'https://via.placeholder.com/300x200?text=Rose'), ('ลิลลี่', 'ดอกลิลลี่ขาว', 40.0, 1, 'https://via.placeholder.com/300x200?text=Lily')")
        cursor.execute('SELECT COUNT(*) FROM images')
        if cursor.fetchone()[0] == 0:
            conn.execute("INSERT INTO images (flower_id, image_url) VALUES (1, 'https://via.placeholder.com/300x200?text=Rose1'), (1, 'https://via.placeholder.com/300x200?text=Rose2'), (2, 'https://via.placeholder.com/300x200?text=Lily1')")

init_db()

@app.route('/')
def index():
    db = get_db()
    flowers = db.execute('SELECT f.*, c.name as category_name FROM flowers f LEFT JOIN categories c ON f.category_id = c.id').fetchall()
    categories = db.execute('SELECT * FROM categories').fetchall()
    return render_template('index.html', mode='home', flowers=flowers, categories=categories)

@app.route('/add_flower', methods=['GET', 'POST'])
def add_flower():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = float(request.form['price'])
        category_id = int(request.form['category_id'])
        image_url = request.form['image_url']
        db = get_db()
        db.execute('INSERT INTO flowers (name, description, price, category_id, image_url) VALUES (?, ?, ?, ?, ?)', (name, description, price, category_id, image_url))
        db.commit()
        return redirect(url_for('index'))
    db = get_db()
    categories = db.execute('SELECT * FROM categories').fetchall()
    return render_template('index.html', mode='add_flower', categories=categories)

@app.route('/edit_flower/<int:id>', methods=['GET', 'POST'])
def edit_flower(id):
    db = get_db()
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = float(request.form['price'])
        category_id = int(request.form['category_id'])
        image_url = request.form['image_url']
        db.execute('UPDATE flowers SET name=?, description=?, price=?, category_id=?, image_url=? WHERE id=?', (name, description, price, category_id, image_url, id))
        db.commit()
        return redirect(url_for('index'))
    flower = db.execute('SELECT * FROM flowers WHERE id=?', (id,)).fetchone()
    categories = db.execute('SELECT * FROM categories').fetchall()
    return render_template('index.html', mode='edit_flower', flower=flower, categories=categories)

@app.route('/delete_flower/<int:id>')
def delete_flower(id):
    db = get_db()
    db.execute('DELETE FROM flowers WHERE id=?', (id,))
    db.commit()
    return redirect(url_for('index'))

@app.route('/add_category', methods=['GET', 'POST'])
def add_category():
    if request.method == 'POST':
        name = request.form['name']
        db = get_db()
        db.execute('INSERT INTO categories (name) VALUES (?)', (name,))
        db.commit()
        return redirect(url_for('index'))
    return render_template('index.html', mode='add_category')

@app.route('/edit_category/<int:id>', methods=['GET', 'POST'])
def edit_category(id):
    db = get_db()
    if request.method == 'POST':
        name = request.form['name']
        db.execute('UPDATE categories SET name=? WHERE id=?', (name, id))
        db.commit()
        return redirect(url_for('index'))
    category = db.execute('SELECT * FROM categories WHERE id=?', (id,)).fetchone()
    return render_template('index.html', mode='edit_category', category=category)

@app.route('/delete_category/<int:id>')
def delete_category(id):
    db = get_db()
    db.execute('DELETE FROM categories WHERE id=?', (id,))
    db.commit()
    return redirect(url_for('index'))

@app.route('/flower/<int:id>/images')
def flower_images(id):
    db = get_db()
    flower = db.execute('SELECT * FROM flowers WHERE id=?', (id,)).fetchone()
    images = db.execute('SELECT * FROM images WHERE flower_id=?', (id,)).fetchall()
    return render_template('index.html', mode='flower_images', flower=flower, images=images)

@app.route('/add_image/<int:flower_id>', methods=['GET', 'POST'])
def add_image(flower_id):
    if request.method == 'POST':
        image_url = request.form['image_url']
        db = get_db()
        db.execute('INSERT INTO images (flower_id, image_url) VALUES (?, ?)', (flower_id, image_url))
        db.commit()
        return redirect(url_for('flower_images', id=flower_id))
    return render_template('index.html', mode='add_image', flower_id=flower_id)

@app.route('/delete_image/<int:id>')
def delete_image(id):
    db = get_db()
    image = db.execute('SELECT * FROM images WHERE id=?', (id,)).fetchone()
    flower_id = image['flower_id']
    db.execute('DELETE FROM images WHERE id=?', (id,))
    db.commit()
    return redirect(url_for('flower_images', id=flower_id))

if __name__ == '__main__':
    app.run(debug=True)