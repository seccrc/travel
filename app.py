from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import os

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'travel.db')

CATEGORIES = ['맛집', '카페', '숙소', '여행지']

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS places (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                name TEXT NOT NULL,
                region TEXT,
                address TEXT,
                link TEXT,
                phone TEXT,
                photo_url TEXT,
                memo TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()

@app.route('/')
def index():
    category = request.args.get('category', '')
    region = request.args.get('region', '')
    q = request.args.get('q', '')

    with get_db() as conn:
        query = 'SELECT * FROM places WHERE 1=1'
        params = []
        if category:
            query += ' AND category = ?'
            params.append(category)
        if region:
            query += ' AND region LIKE ?'
            params.append(f'%{region}%')
        if q:
            query += ' AND (name LIKE ? OR address LIKE ? OR memo LIKE ?)'
            params += [f'%{q}%', f'%{q}%', f'%{q}%']
        query += ' ORDER BY created_at DESC'
        places = conn.execute(query, params).fetchall()

    return render_template('index.html',
                           places=places,
                           categories=CATEGORIES,
                           selected_category=category,
                           region=region, q=q)

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        with get_db() as conn:
            conn.execute('''
                INSERT INTO places (category, name, region, address, link, phone, photo_url, memo)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                request.form['category'],
                request.form['name'],
                request.form.get('region', ''),
                request.form.get('address', ''),
                request.form.get('link', ''),
                request.form.get('phone', ''),
                request.form.get('photo_url', ''),
                request.form.get('memo', ''),
            ))
            conn.commit()
        return redirect(url_for('index'))
    return render_template('form.html', categories=CATEGORIES, place=None)

@app.route('/edit/<int:place_id>', methods=['GET', 'POST'])
def edit(place_id):
    with get_db() as conn:
        if request.method == 'POST':
            conn.execute('''
                UPDATE places SET category=?, name=?, region=?, address=?, link=?, phone=?, photo_url=?, memo=?
                WHERE id=?
            ''', (
                request.form['category'],
                request.form['name'],
                request.form.get('region', ''),
                request.form.get('address', ''),
                request.form.get('link', ''),
                request.form.get('phone', ''),
                request.form.get('photo_url', ''),
                request.form.get('memo', ''),
                place_id
            ))
            conn.commit()
            return redirect(url_for('index'))
        place = conn.execute('SELECT * FROM places WHERE id=?', (place_id,)).fetchone()
    return render_template('form.html', categories=CATEGORIES, place=place)

@app.route('/delete/<int:place_id>', methods=['POST'])
def delete(place_id):
    with get_db() as conn:
        conn.execute('DELETE FROM places WHERE id=?', (place_id,))
        conn.commit()
    return redirect(url_for('index'))

@app.route('/detail/<int:place_id>')
def detail(place_id):
    with get_db() as conn:
        place = conn.execute('SELECT * FROM places WHERE id=?', (place_id,)).fetchone()
    return render_template('detail.html', place=place)

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
