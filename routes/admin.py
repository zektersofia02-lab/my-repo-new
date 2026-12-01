import os
import sqlite3
from flask import Blueprint, current_app, redirect, render_template, request, url_for

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def get_db_connection():
    db_path = (
        current_app.config.get('DATABASE_PATH')
        or current_app.config.get('DATABASE')
        or os.environ.get('DATABASE_PATH', 'db.sqlite')
    )
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


@admin_bp.route('/categories', methods=['GET', 'POST'])
def manage_categories():
    conn = get_db_connection()

    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        if name:
            conn.execute('INSERT INTO categories (name, description) VALUES (?, ?)', (name, description))
            conn.commit()
        conn.close()
        return redirect(url_for('admin.manage_categories'))

    categories = conn.execute('SELECT * FROM categories').fetchall()
    conn.close()

    return render_template('admin/categories.html', categories=categories)