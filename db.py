import os
import mysql.connector

DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": os.environ.get("SHOESHOP_DB_PASSWORD", ""),
    "database": "shoe_shop_v2",
    "charset": "utf8mb4",
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def check_user(login):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
    SELECT u.id AS user_id, u.last_name, u.first_name, u.middle_name, r.name AS role_name
    FROM users u
    JOIN roles r ON u.role_id = r.id
    WHERE u.login = %s
    """
    cursor.execute(query, (login,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user


def get_products():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
    SELECT
        p.id AS product_id, p.category_id, p.name, p.photo, p.description, p.composition, p.price,
        c.name AS category_name, m.name AS manufacturer_name,
        COALESCE(SUM(si.quantity), 0) AS total_stock,
        CASE
            WHEN COUNT(last_month_orders.product_id) = 0 THEN 25 ELSE 0
        END AS discount_percent
    FROM products p
    JOIN categories c ON p.category_id = c.id
    JOIN manufacturers m ON p.manufacturer_id = m.id
    LEFT JOIN stock_items si ON p.id = si.product_id
    LEFT JOIN (
        SELECT DISTINCT oi.product_id
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.id
        WHERE MONTH(o.order_date) = MONTH(DATE_SUB(CURDATE(), INTERVAL 1 MONTH))
          AND YEAR(o.order_date) = YEAR(DATE_SUB(CURDATE(), INTERVAL 1 MONTH))
    ) last_month_orders ON p.id = last_month_orders.product_id
    GROUP BY p.id, p.category_id, p.name, p.photo, p.description, p.composition, p.price, c.name, m.name
    ORDER BY p.id
    """
    cursor.execute(query)
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return products


def get_product_by_id(product_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
        SELECT p.*, c.name AS category_name, m.name AS manufacturer_name,
        CASE WHEN EXISTS (SELECT 1 FROM order_items oi JOIN orders o ON o.id=oi.order_id
        WHERE oi.product_id=p.id AND YEAR(o.order_date)=YEAR(DATE_SUB(CURDATE(), INTERVAL 1 MONTH))
        AND MONTH(o.order_date)=MONTH(DATE_SUB(CURDATE(), INTERVAL 1 MONTH))) THEN 0 ELSE 25 END AS discount_percent
        FROM products p
        JOIN categories c ON p.category_id = c.id
        JOIN manufacturers m ON p.manufacturer_id = m.id
        WHERE p.id = %s
        """, (product_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def get_product_sizes(product_id, include_empty=False):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
        SELECT s.id, s.value, si.quantity
        FROM stock_items si
        JOIN sizes s ON si.size_id = s.id
        WHERE si.product_id = %s AND (si.quantity > 0 OR %s)
        ORDER BY s.value
        """, (product_id, include_empty))
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def get_catalog_options():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id AS category_id, name AS category_name FROM categories ORDER BY name")
        categories = cursor.fetchall()
        return {"categories": categories}
    finally:
        cursor.close()
        conn.close()


def get_users_list():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, last_name, first_name, middle_name FROM users ORDER BY last_name")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    return users


def get_orders():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
    SELECT o.id, o.order_number, o.order_date,
           u.id AS user_id, u.last_name, u.first_name, u.middle_name
    FROM orders o
    LEFT JOIN users u ON o.user_id = u.id
    ORDER BY o.order_date DESC, o.id DESC
    """
    cursor.execute(query)
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return orders


def get_order(order_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
        SELECT o.id, o.order_number, o.order_date, o.user_id,
               u.last_name, u.first_name, u.middle_name
        FROM orders o
        LEFT JOIN users u ON o.user_id = u.id
        WHERE o.id = %s
        """, (order_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def get_order_items(order_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
    SELECT oi.id AS order_item_id, oi.product_id, oi.size_id, oi.quantity,
           p.name AS product_name, oi.unit_price AS price, s.value AS size_value,
           m.name AS manufacturer_name
    FROM order_items oi
    JOIN products p ON oi.product_id = p.id
    JOIN sizes s ON oi.size_id = s.id
    JOIN manufacturers m ON p.manufacturer_id = m.id
    WHERE oi.order_id = %s
    """
    cursor.execute(query, (order_id,))
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    return items


def create_order(user_id, items):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COALESCE(MAX(order_number), 0) + 1 FROM orders")
        order_num = cursor.fetchone()[0]
        cursor.execute("INSERT INTO orders (order_number, order_date, user_id) VALUES (%s, CURDATE(), %s)",
                       (order_num, user_id))
        order_id = cursor.lastrowid
        if not items:
            raise ValueError("Заказ пуст")
        for item in items:
            qty = int(item['quantity'])
            if qty <= 0:
                raise ValueError("Количество должно быть положительным")
            pid, sid = item['product_id'], item['size_id']
            cursor.execute("UPDATE stock_items SET quantity=quantity-%s WHERE product_id=%s AND size_id=%s AND quantity >= %s", (qty,pid,sid,qty))
            if cursor.rowcount != 1:
                raise ValueError("Недостаточно товара на складе. Обновите корзину.")
            cursor.execute("""SELECT ROUND(p.price * CASE WHEN EXISTS (
                SELECT 1 FROM order_items oi JOIN orders o ON o.id=oi.order_id
                WHERE oi.product_id=p.id AND YEAR(o.order_date)=YEAR(DATE_SUB(CURDATE(), INTERVAL 1 MONTH))
                AND MONTH(o.order_date)=MONTH(DATE_SUB(CURDATE(), INTERVAL 1 MONTH))) THEN 1 ELSE 0.75 END, 2)
                FROM products p WHERE p.id=%s""", (pid,))
            price = cursor.fetchone()[0]
            cursor.execute("INSERT INTO order_items (order_id,product_id,size_id,quantity,unit_price) VALUES (%s,%s,%s,%s,%s)", (order_id,pid,sid,qty,price))
        conn.commit()
        return order_id
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def update_order_date(order_id, new_date):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE orders SET order_date = %s WHERE id = %s", (new_date, order_id))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def delete_order_item(order_id, order_item_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT product_id, size_id, quantity
            FROM order_items
            WHERE id = %s AND order_id = %s
        """, (order_item_id, order_id))
        item = cursor.fetchone()
        if not item:
            raise Exception("Позиция заказа не найдена")
        cursor.execute("""
            UPDATE stock_items SET quantity = quantity + %s
            WHERE product_id = %s AND size_id = %s
        """, (item['quantity'], item['product_id'], item['size_id']))
        cursor.execute("DELETE FROM order_items WHERE id = %s", (order_item_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

def delete_order(order_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id FROM orders WHERE id=%s FOR UPDATE", (order_id,))
        if not cursor.fetchone():
            raise ValueError("Заказ не найден")
        cursor.execute("SELECT product_id,size_id,quantity FROM order_items WHERE order_id=%s FOR UPDATE", (order_id,))
        for item in cursor.fetchall():
            cursor.execute("UPDATE stock_items SET quantity=quantity+%s WHERE product_id=%s AND size_id=%s", (item['quantity'],item['product_id'],item['size_id']))
        cursor.execute("DELETE FROM orders WHERE id=%s", (order_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def save_order_changes(order_id, new_date, removed_ids):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id FROM orders WHERE id=%s FOR UPDATE", (order_id,))
        if not cursor.fetchone():
            raise ValueError("Заказ не найден")
        for item_id in removed_ids:
            cursor.execute("SELECT product_id,size_id,quantity FROM order_items WHERE id=%s AND order_id=%s FOR UPDATE", (item_id, order_id))
            item = cursor.fetchone()
            if not item:
                raise ValueError("Позиция уже изменена. Откройте заказ заново.")
            cursor.execute("UPDATE stock_items SET quantity=quantity+%s WHERE product_id=%s AND size_id=%s", (item['quantity'], item['product_id'], item['size_id']))
            if cursor.rowcount != 1:
                raise ValueError("Складская позиция не найдена")
            cursor.execute("DELETE FROM order_items WHERE id=%s", (item_id,))
        cursor.execute("UPDATE orders SET order_date=%s WHERE id=%s", (new_date, order_id))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
