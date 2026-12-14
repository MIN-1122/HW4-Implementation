"""資料層 (Entity)：ProductData(商品資料庫)、ReviewData(買家評論資料庫)
使用 SQLite，第一次執行時自動建表並放入範例資料。"""
import os
import sqlite3

from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shop.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# (id, 名稱, 分類, 價格, 材質, 規格, 庫存, 圖示, 背景色)
PRODUCTS = [
    (1, "三層小型置物櫃", "生活用品", 799, "塑膠 PP", "40x30x90 cm,三層", 15, "🗄️", "#dbeafe"),
    (2, "木質收納置物櫃", "生活用品", 1580, "松木", "50x35x100 cm,四層", 6, "🪵", "#fde7c8"),
    (3, "折疊式衣物收納箱", "生活用品", 299, "不織布", "45x30x30 cm", 40, "🧺", "#e0f2e9"),
    (4, "多功能掛勾組(10入)", "生活用品", 89, "ABS 塑膠", "承重 3 kg", 0, "🪝", "#f3e1f5"),
    (5, "無線藍牙耳機", "3C電子", 1290, "ABS + 矽膠", "藍牙 5.3,續航 24 小時", 20, "🎧", "#e0e7ff"),
    (6, "20000mAh 行動電源", "3C電子", 890, "鋁合金", "20000mAh,雙孔輸出", 12, "🔋", "#fee2e2"),
    (7, "機械式鍵盤", "3C電子", 1990, "ABS + 金屬", "87 鍵,青軸", 3, "⌨️", "#e2e8f0"),
    (8, "純棉大學T", "服飾", 399, "100% 純棉", "S/M/L/XL", 30, "👕", "#fef3c7"),
    (9, "防潑水後背包", "服飾", 1190, "尼龍", "容量 25L,可放 15 吋筆電", 8, "🎒", "#ccfbf1"),
    (10, "即食燕麥片(12包)", "食品", 249, "燕麥", "30g x 12 包", 50, "🥣", "#fde68a"),
]
# 「家電」分類刻意沒有商品,用來示範 UC5 的 2(b)「此分類目前沒有商品」
CATEGORIES = ["生活用品", "3C電子", "服飾", "食品", "家電"]

# 預設會員帳號 (UC3 登入會員用)
DEFAULT_EMAIL = "admin@gmail.com"
DEFAULT_PASSWORD = "admin123"

REVIEWS = [
    (1, "小明", 5, "組裝很簡單,放在宿舍剛剛好。"),
    (1, "阿華", 4, "有點輕,但價格划算。"),
    (1, "Amy", 5, "大一新生推薦!"),
    (2, "小美", 5, "木頭質感很好,很穩。"),
    (2, "大偉", 4, "運送比較久,但商品沒問題。"),
    (3, "Kevin", 4, "收納衣服很方便。"),
    (4, "小陳", 3, "掛勾承重普通,現在缺貨了。"),
    (5, "Jason", 5, "音質不錯,續航力強。"),
    (5, "Lisa", 4, "連線穩定。"),
    (6, "阿傑", 5, "出門一天不怕沒電。"),
    (7, "Tom", 5, "手感很棒,打字聲音有點大。"),
    (8, "小花", 4, "尺寸標準,質料舒服。"),
    (9, "阿明", 5, "防水效果很好,下雨天也安心。"),
]


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS product (
            id INTEGER PRIMARY KEY, name TEXT, category TEXT, price INTEGER,
            material TEXT, spec TEXT, stock INTEGER, icon TEXT, color TEXT);
        CREATE TABLE IF NOT EXISTS review (
            id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER,
            reviewer TEXT, rating INTEGER, content TEXT);
        CREATE TABLE IF NOT EXISTS member (
            id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE,
            password_hash TEXT, verified INTEGER DEFAULT 1);
        """
    )
    if cur.execute("SELECT COUNT(*) FROM member").fetchone()[0] == 0:
        cur.execute("INSERT INTO member (email, password_hash, verified) VALUES (?,?,1)",
                    (DEFAULT_EMAIL, generate_password_hash(DEFAULT_PASSWORD)))
    if cur.execute("SELECT COUNT(*) FROM product").fetchone()[0] == 0:
        cur.executemany("INSERT INTO product VALUES (?,?,?,?,?,?,?,?,?)", PRODUCTS)
        cur.executemany(
            "INSERT INTO review (product_id, reviewer, rating, content) VALUES (?,?,?,?)",
            REVIEWS,
        )
    conn.commit()
    conn.close()


class ProductData:
    """Entity：商品資料庫 (被 CategoryControl / SearchControl / ProductControl 取用)"""

    def getCategory(self, category):          # UC5: list = getCategory(category)
        conn = get_conn()
        rows = conn.execute("SELECT * FROM product WHERE category = ? ORDER BY id", (category,)).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def findByKeyword(self, keyword):         # UC6: list = findByKeyword(keyword)
        conn = get_conn()
        like = f"%{keyword}%"
        rows = conn.execute(
            "SELECT * FROM product WHERE name LIKE ? OR category LIKE ? OR material LIKE ? ORDER BY id",
            (like, like, like),
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def getProduct(self, productid):          # UC7: info = getProduct(productid)
        conn = get_conn()
        row = conn.execute("SELECT * FROM product WHERE id = ?", (productid,)).fetchone()
        conn.close()
        return dict(row) if row else None

    def getCategories(self):
        return CATEGORIES


class ReviewData:
    """Entity：買家評論資料庫 (被 ProductControl 取用)"""

    def getReviews(self, productid):          # UC7: reviews = getReviews(productid)
        conn = get_conn()
        rows = conn.execute("SELECT * FROM review WHERE product_id = ? ORDER BY id DESC", (productid,)).fetchall()
        conn.close()
        return [dict(r) for r in rows]


class MemberData:
    """Entity：會員資料庫 (被 LoginControl 取用)"""

    def checkAccount(self, email, password):   # UC3: ok = checkAccount(email, password)
        conn = get_conn()
        row = conn.execute("SELECT * FROM member WHERE email = ?", (email,)).fetchone()
        conn.close()
        if row is None or not row["verified"]:  # 未註冊或尚未完成電子信箱驗證
            return False
        return check_password_hash(row["password_hash"], password)
