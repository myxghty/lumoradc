import sqlite3
from contextlib import closing

with sqlite3.connect("scores.db") as con:
    cursor = con.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            user_id INTEGER PRIMARY KEY,
            score INTEGER NOT NULL DEFAULT 0
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            user_id INTEGER NOT NULL,
            item VARCHAR(80) NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0,
            money INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (user_id, item)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS warns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            mod_id INTEGER NOT NULL,
            reason TEXT NOT NULL,
            time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS levels (
            user_id INTEGER PRIMARY KEY,
            exp INTEGER NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS streaks (
            user_id INTEGER PRIMARY KEY,
            streak INTEGER NOT NULL DEFAULT 0
        )
    """)
def add_score(user_id: int, points: int):
 try:
    with sqlite3.connect("scores.db") as con:
        cursor = con.cursor()
        
        cursor.execute("""
            INSERT INTO scores (user_id, score)
            VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                score = score + excluded.score
        """, (user_id, points))
 finally:
    con.close()

def top_10() -> str:
    with closing(sqlite3.connect("scores.db")) as conn:
        cursor = conn.execute("""
            SELECT user_id, money
            FROM items
            ORDER BY money DESC
            LIMIT 10
        """)
        top_users = cursor.fetchall()

    if not top_users:
        return "No scores recorded yet."

    lines = [
        f"{rank}. <@{user_id}> - {money}"
        for rank, (user_id, money) in enumerate(top_users, start=1)
    ]
    return "\n".join(lines)

def fetch_score(user_id):
    with closing(sqlite3.connect("scores.db")) as conn:
        cursor = conn.execute("""
            SELECT score
            FROM scores
            WHERE user_id = (?)
        """, (user_id,))
        stats = cursor.fetchone()
    if stats is None:
        return 0
    else:
        return stats[0]

def gift(user_id1,amount,user_id2):
    try:
        with sqlite3.connect("scores.db") as con:
            cursor = con.cursor()
        
            cursor.execute(
                "UPDATE scores SET score = score - ? WHERE user_id = ?",
            (amount, user_id1),)

            cursor.execute(
            """
                INSERT INTO scores (user_id, score)
                VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    score = score + excluded.score
            """,
          (user_id2, amount),)
    finally:
        con.close()

def remove_score(user_id,amount):
    try:
        with sqlite3.connect("scores.db") as con:
            cursor = con.cursor()
        
            cursor.execute(
                "UPDATE scores SET score = score - ? WHERE user_id = ?",
            (amount, user_id),)
    finally:
        con.close()

def add_items(user_id,item,amount):
    try:
        with sqlite3.connect("scores.db") as con:
            cursor = con.cursor()
        
            cursor.execute(
                """INSERT INTO items(user_id,item,quantity) VALUES (?,?,?) ON CONFLICT(user_id, item) DO UPDATE SET quantity = quantity + excluded.quantity""",
            (user_id,item,amount),)
    finally:
        con.close()

def remove_items(user_id,item,amount):
    try:
        with sqlite3.connect("scores.db") as con:
            cursor = con.cursor()
        
            cursor.execute(
                "UPDATE items SET quantity =  quantity - ? WHERE user_id = ? AND item = ?",
            (amount,user_id,item),)
    finally:
        con.close()

def fetch_items(user_id):
    with closing(sqlite3.connect("scores.db")) as conn:
        cursor = conn.execute("""
            SELECT item, quantity
            FROM items
            WHERE user_id = ? AND quantity > 0 AND item != 'money'
            ORDER BY item ASC
        """,(user_id,))
        items = cursor.fetchall()

    if not items:
        return "No items yet, try /open"

    lines = [
        f" {item}  x{quantity}"
        for item, quantity in items
    ]
    return "\n".join(lines)

def fetch_item_quan(user_id,item):
    with closing(sqlite3.connect("scores.db")) as conn:
        cursor = conn.execute("""
            SELECT quantity
            FROM items
            WHERE user_id = ? AND item = ?
        """,(user_id,item))
        items = cursor.fetchone()

    if not items:
        return 0

    return items[0]

def fetch_item(user_id,item):
    with closing(sqlite3.connect("scores.db")) as conn:
        cursor = conn.execute("""
            SELECT item
            FROM items
            WHERE user_id = ? AND item = ? AND quantity > 0
        """,(user_id,item))
        items = cursor.fetchone()

    if not items:
        return 0

    return 1
def fetch_warning(user_id):
    with closing(sqlite3.connect("scores.db")) as conn:
        cursor = conn.execute("""
            SELECT id, mod_id, reason, time
            FROM warns
            WHERE user_id = ?
            ORDER BY id DESC
        """,(user_id,))
        items = cursor.fetchall()
    return items

def add_warning(user_id,mod_id,reason):
    try:
        with sqlite3.connect("scores.db") as con:
            cursor = con.cursor()
        
            cursor.execute(
                """INSERT INTO warns(user_id,mod_id,reason) 
                VALUES (?,?,?) 
                """,
            (user_id,mod_id,reason),)
    finally:
        con.close()
    
def remove_warning(user_id, amount):
    try:
        with sqlite3.connect("scores.db") as con:
            cursor = con.cursor()
        
            cursor.execute(
                """DELETE FROM warns
                WHERE id IN (
                SELECT id FROM warns
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ?
                )
                """,
            (user_id,amount),)
            return cursor.rowcount
    finally:
        con.close()

def add_levels(user_id,amount):
    try:
        with sqlite3.connect("scores.db") as con:
            cursor = con.cursor()
        
            cursor.execute(
                """INSERT INTO levels(user_id,exp) 
                VALUES (?,?) 
                ON CONFLICT(user_id) 
                DO UPDATE SET
                exp = exp + excluded.exp""",
            (user_id,amount),)
    finally:
        con.close()

def fetch_levels(user_id):
    with closing(sqlite3.connect("scores.db")) as conn:
        cursor = conn.execute("""
            SELECT exp
            FROM levels
            WHERE user_id = ?
        """,(user_id,))
        items = cursor.fetchone()
    if items is None:
        return 0
    else:
        return items[0]

def remove_levels(user_id, amount):
    try:
        with sqlite3.connect("scores.db") as con:
            cursor = con.cursor()
        
            cursor.execute(
                """UPDATE levels
                SET exp = MAX(0, exp - ?)
                WHERE user_id = ?
                """,
            (amount,user_id),)
            return cursor.rowcount
    finally:
        con.close()

def fetch_streak(user_id):
    with closing(sqlite3.connect("scores.db")) as conn:
        cursor = conn.execute("""
            SELECT streak
            FROM streaks
            WHERE user_id = ?
        """,(user_id,))
        items = cursor.fetchone()
    if items is None:
        return 0
    else:
        return items[0]

def set_streaks(user_id,count):
    try:
        with sqlite3.connect("scores.db") as con:
            cursor = con.cursor()
        
            cursor.execute(
                """INSERT INTO streaks(user_id,streak) 
                VALUES (?,?) 
                ON CONFLICT(user_id) 
                DO UPDATE SET
                streak = excluded.streak""",
            (user_id,count),)
    finally:
        con.close()