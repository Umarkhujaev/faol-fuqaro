"""Suhbat holati (FSM) uchun SQLite ombori.

Serverda bot bir nechta jarayonda ishlashi va jarayon qayta ishga tushishi mumkin.
Xotiradagi ombor (MemoryStorage) bunda fuqaroning yarim yuborilgan murojaatini yo'qotadi,
shuning uchun holat bot bazasining o'zida saqlanadi.
"""
import json
import sqlite3
import threading
from typing import Any, Dict, Optional

from aiogram.fsm.state import State
from aiogram.fsm.storage.base import BaseStorage, StateType, StorageKey


class SQLiteStorage(BaseStorage):
    def __init__(self, path: str):
        self.path = path
        self.lock = threading.Lock()
        self.c = sqlite3.connect(path, check_same_thread=False, timeout=15)
        self.c.execute("PRAGMA journal_mode=WAL")
        self.c.execute("CREATE TABLE IF NOT EXISTS fsm(k TEXT PRIMARY KEY, state TEXT, data TEXT)")
        self.c.commit()

    @staticmethod
    def _k(key: StorageKey) -> str:
        return f"{key.bot_id}:{key.chat_id}:{key.user_id}:{key.thread_id or ''}:{key.business_connection_id or ''}:{key.destiny}"

    def _row(self, k):
        return self.c.execute("SELECT state, data FROM fsm WHERE k=?", (k,)).fetchone()

    def _put(self, k, state, data):
        if state is None and not data:
            self.c.execute("DELETE FROM fsm WHERE k=?", (k,))
        else:
            self.c.execute("INSERT INTO fsm(k, state, data) VALUES(?,?,?) ON CONFLICT(k) DO UPDATE SET state=excluded.state, data=excluded.data",
                           (k, state, json.dumps(data or {}, ensure_ascii=False)))
        self.c.commit()

    async def set_state(self, key: StorageKey, state: StateType = None) -> None:
        st = state.state if isinstance(state, State) else state
        k = self._k(key)
        with self.lock:
            row = self._row(k)
            self._put(k, st, json.loads(row[1]) if row and row[1] else {})

    async def get_state(self, key: StorageKey) -> Optional[str]:
        with self.lock:
            row = self._row(self._k(key))
        return row[0] if row else None

    async def set_data(self, key: StorageKey, data: Dict[str, Any]) -> None:
        k = self._k(key)
        with self.lock:
            row = self._row(k)
            self._put(k, row[0] if row else None, dict(data))

    async def get_data(self, key: StorageKey) -> Dict[str, Any]:
        with self.lock:
            row = self._row(self._k(key))
        return json.loads(row[1]) if row and row[1] else {}

    async def close(self) -> None:
        with self.lock:
            self.c.close()
