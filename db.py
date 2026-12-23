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
            SELECT user_id, score
            FROM scores
            ORDER BY score DESC
            LIMIT 10
        """)
        top_users = cursor.fetchall()

    if not top_users:
        return "No scores recorded yet."

    lines = [
        f"{rank}. <@{user_id}> - {score}"
        for rank, (user_id, score) in enumerate(top_users, start=1)
    ]
    return "\n".join(lines)

def fetch(user_id):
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