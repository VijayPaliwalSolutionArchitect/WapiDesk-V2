"""tests/test_backup_restore.py — Verified SQLite Online Backup & Restore Drill."""

from __future__ import annotations
import tempfile
import time
from pathlib import Path
from app.storage import Store


def test_sqlite_online_backup_restore_and_integrity(test_store):
    with tempfile.TemporaryDirectory() as tmpdir:
        backup_file = str(Path(tmpdir) / "wapidesk_snapshot.db")
        
        # 1. Measure backup duration
        t0 = time.perf_counter()
        test_store.backup_to_file(backup_file)
        backup_duration_ms = (time.perf_counter() - t0) * 1000.0

        assert Path(backup_file).exists()
        assert Path(backup_file).stat().st_size > 0
        assert backup_duration_ms < 500.0  # Fast snapshot drill

        # 2. Restore into fresh clean store instance
        t1 = time.perf_counter()
        restored_store = Store(backup_file)
        restore_duration_ms = (time.perf_counter() - t1) * 1000.0

        assert restore_duration_ms < 500.0
        assert restored_store.integrity_check() == "ok"

        # 3. Verify row counts across critical tables
        cur_orig = test_store.conn.cursor()
        cur_rest = restored_store.conn.cursor()

        tables = ["knowledge", "orders", "services", "memory", "optout", "meta_templates"]
        for t in tables:
            cur_orig.execute(f"SELECT COUNT(*) FROM {t}")
            cnt_orig = cur_orig.fetchone()[0]
            cur_rest.execute(f"SELECT COUNT(*) FROM {t}")
            cnt_rest = cur_rest.fetchone()[0]
            assert cnt_orig == cnt_rest, f"Row count mismatch on table {t}: {cnt_orig} vs {cnt_rest}"

        restored_store.conn.close()
