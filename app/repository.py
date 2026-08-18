import sqlite3
import os
from app.config import DB_PATH

class SQLiteTaskRepository:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        db_dir = os.path.dirname(self.db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    done BOOLEAN DEFAULT 0
                );
            """)
            cur.execute("SELECT COUNT(*) AS count FROM tasks;")
            if cur.fetchone()["count"] == 0:
                cur.executemany(
                    "INSERT INTO tasks (title, done) VALUES (?, ?);",
                    [
                        ("Learn Docker", 1),
                        ("Containerize SQLite", 1),
                        ("Verify Volume Persistence", 0),
                    ],
                )
            conn.commit()

    def get_all(self):
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, title, done FROM tasks ORDER BY id ASC;")
            return [{"id": r["id"], "title": r["title"], "done": bool(r["done"])} for r in cur.fetchall()]

    def get_by_id(self, task_id: int):
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, title, done FROM tasks WHERE id = ?;", (task_id,))
            row = cur.fetchone()
            return {"id": row["id"], "title": row["title"], "done": bool(row["done"])} if row else None

    def create(self, title: str, done: bool = False):
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO tasks (title, done) VALUES (?, ?);", (title, int(done)))
            task_id = cur.lastrowid
            conn.commit()
        return self.get_by_id(task_id)

    def update(self, task_id: int, title: str, done: bool):
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE tasks SET title = ?, done = ? WHERE id = ?;", (title, int(done), task_id))
            if cur.rowcount == 0:
                return None
            conn.commit()
        return self.get_by_id(task_id)

    def delete(self, task_id: int):
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM tasks WHERE id = ?;", (task_id,))
            conn.commit()
            return cur.rowcount > 0