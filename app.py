import os
import sqlite3
from flask import Flask, render_template, jsonify, request, redirect, url_for
from flasgger import Swagger
from flask_cors import CORS

from models import init_db, close_db
from routes.shop import shop_bp
from routes.admin import admin_bp
from routes.v1 import api_v1
from routes.v2 import api_v2

app = Flask(__name__)

app.secret_key = os.environ.get('SECRET_KEY', 'super-secret-key-12345')
app.config['SECRET_KEY'] = app.secret_key

CORS(app, resources={r"/api/*": {"origins": "*"}})

db_path = os.environ.get('DATABASE_PATH', '/app/data/database.db')
db_dir = os.path.dirname(db_path)
if db_dir:
    os.makedirs(db_dir, exist_ok=True)

app.config['DATABASE_PATH'] = db_path
app.config['DATABASE'] = db_path

init_db(app)
app.teardown_appcontext(close_db)

swagger = Swagger(app)

app.register_blueprint(shop_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(api_v1)
app.register_blueprint(api_v2)


def validate_product(data):
    errors = []
    if not data or not str(data.get('title', '')).strip():
        errors.append("Поле title обов'язкове")
    price = (data or {}).get('price')
    if not isinstance(price, (int, float)) or isinstance(price, bool) or price < 0:
        errors.append("Поле price має бути невід'ємним числом")
    return errors


@app.route('/health', methods=['GET'])
def health():
    try:
        conn = sqlite3.connect(app.config['DATABASE_PATH'], timeout=5)
        try:
            cur = conn.cursor()
            cur.execute('SELECT 1')
            cur.fetchone()
        finally:
            conn.close()
        return jsonify({'status': 'ok', 'database': 'connected'}), 200
    except sqlite3.Error as exc:
        return jsonify({'status': 'error', 'database': 'disconnected', 'detail': str(exc)}), 500


@app.route('/')
def index():
    return render_template('index.html', title='Головна')


@app.route('/about')
def about():
    return render_template('about.html', title='Про нас')


@app.route('/api-demo')
def api_demo():
    return render_template('api-demo.html')


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        conn = sqlite3.connect(app.config['DATABASE_PATH'])
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO feedback (name, email, message) VALUES (?, ?, ?)",
                (name, email, message),
            )
            conn.commit()
        finally:
            conn.close()

        return redirect(url_for('contact'))

    return render_template('contact.html', title='Контакти')


# Глобальні обробники помилок у деталізованому JSON-форматі
@app.errorhandler(400)
def bad_request(error):
    return jsonify({
        "error": {
            "code": 400,
            "message": "Bad Request",
            "details": error.description if hasattr(error, 'description') else "Некоректний запит"
        }
    }), 400


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": {
            "code": 404,
            "message": "Not Found",
            "details": error.description if hasattr(error, 'description') else "Ресурс не знайдено"
        }
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        "error": {
            "code": 405,
            "message": "Method Not Allowed",
            "details": "HTTP-метод не підтримується для цього маршруту"
        }
    }), 405


@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({
        "error": {
            "code": 500,
            "message": "Internal Server Error",
            "details": "Внутрішня помилка сервера"
        }
    }), 500


if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_DEBUG', '0') == '1'
    app.run(host='0.0.0.0', port=5000, debug=debug_mode)