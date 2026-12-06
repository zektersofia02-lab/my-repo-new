from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import get_db

shop_bp = Blueprint('shop', __name__)


def get_services_stats(db):
    """Повертає базову статистику по всіх послугах у таблиці products."""
    row = db.execute('''
        SELECT
            COUNT(*) AS total_count,
            MIN(price) AS min_price,
            MAX(price) AS max_price,
            AVG(price) AS avg_price
        FROM products
    ''').fetchone()

    total_count = row['total_count'] if row and row['total_count'] is not None else 0

    if total_count == 0:
        return {
            'total_count': 0,
            'min_price': None,
            'max_price': None,
            'avg_price': None,
        }

    return {
        'total_count': total_count,
        'min_price': row['min_price'],
        'max_price': row['max_price'],
        'avg_price': round(row['avg_price'], 2) if row['avg_price'] is not None else None,
    }


@shop_bp.route('/services')
def services():
    """Каталог послуг з підтримкою пошуку та фільтрації за ціною"""
    db = get_db()
    search_query = request.args.get('q', '').strip()
    min_price_raw = request.args.get('min_price', '').strip()
    max_price_raw = request.args.get('max_price', '').strip()

    min_price = None
    max_price = None
    filter_error = None

    if min_price_raw != '':
        try:
            min_price = float(min_price_raw)
            if min_price < 0:
                filter_error = "Мінімальна ціна не може бути від'ємною."
                min_price = None
        except ValueError:
            filter_error = "Мінімальна ціна має бути числом."

    if not filter_error and max_price_raw != '':
        try:
            max_price = float(max_price_raw)
            if max_price < 0:
                filter_error = "Максимальна ціна не може бути від'ємною."
                max_price = None
        except ValueError:
            filter_error = "Максимальна ціна має бути числом."

    if not filter_error and min_price is not None and max_price is not None and min_price > max_price:
        filter_error = "Мінімальна ціна не може бути більшою за максимальну."
        min_price = None
        max_price = None

    sql = "SELECT * FROM products WHERE 1=1"
    params = []

    if not filter_error:
        if search_query:
            sql += " AND (title LIKE ? OR description LIKE ?)"
            pattern = f"%{search_query}%"
            params.extend([pattern, pattern])

        if min_price is not None:
            sql += " AND price >= ?"
            params.append(min_price)

        if max_price is not None:
            sql += " AND price <= ?"
            params.append(max_price)

    items = db.execute(sql, params).fetchall()
    stats = get_services_stats(db)

    return render_template(
        'services.html',
        services=items,
        title='Послуги та каталог',
        search_query=search_query,
        min_price=min_price_raw if filter_error is None else '',
        max_price=max_price_raw if filter_error is None else '',
        filter_error=filter_error,
        stats=stats,
    )


@shop_bp.route('/order/<int:product_id>', methods=['POST'])
def make_order(product_id):
    """Створення замовлення (кошик) та редирект на сторінку замовлень"""
    db = get_db()
    product = db.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    
    if product:
        db.execute('INSERT INTO orders (product_id, status) VALUES (?, ?)', (product_id, 'Новий'))
        db.commit()
        flash(f'Успішно замовлено послугу "{product["title"]}"!', 'success')
    else:
        flash('Помилка: послугу не знайдено.', 'error')
        
    return redirect(url_for('shop.view_orders'))


@shop_bp.route('/orders')
def view_orders():
    """Сторінка кошика та перегляду замовлень із JOIN-запитом до бази даних"""
    db = get_db()
    orders_data = db.execute('''
        SELECT orders.id, products.title, products.price, orders.status 
        FROM orders 
        JOIN products ON orders.product_id = products.id
        ORDER BY orders.id DESC
    ''').fetchall()
    
    return render_template('orders.html', orders=orders_data)


@shop_bp.route('/order/delete/<int:order_id>', methods=['POST'])
def delete_order(order_id):
    """Скасування (видалення) замовлення з кошика"""
    db = get_db()
    db.execute('DELETE FROM orders WHERE id = ?', (order_id,))
    db.commit()
    flash('Замовлення успішно скасовано.', 'success')
    return redirect(url_for('shop.view_orders'))