import sqlite3
import numpy as np

class LongTermMemory:
    def __init__(self, db_path: str = "long_term_memory.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY,
                    content TEXT,
                    embedding BLOB
                )
            ''')
            conn.commit()

    def store(self, content: str, embedding: np.ndarray):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO memories (content, embedding) VALUES (?, ?)",
                (content, embedding.tobytes())
            )
            conn.commit()

    def search(self, query_embedding: np.ndarray, top_k: int = 5):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, content, embedding FROM memories")
            rows = cursor.fetchall()
            
        results = []
        for row in rows:
            mem_id, content, emb_bytes = row
            emb = np.frombuffer(emb_bytes, dtype=query_embedding.dtype)
            
            norm_q = np.linalg.norm(query_embedding)
            norm_e = np.linalg.norm(emb)
            if norm_q == 0 or norm_e == 0:
                sim = 0.0
            else:
                sim = np.dot(query_embedding, emb) / (norm_q * norm_e)
                
            results.append((mem_id, content, sim))
            
        results.sort(key=lambda x: x[2], reverse=True)
        return results[:top_k]
