import threading

from core.storage import JSONStorage


def test_crud_and_soft_delete(tmp_path):
    storage = JSONStorage(data_dir=str(tmp_path))

    storage.add("checkpoints", {"id": "cp-1", "name": "Lobby", "deleted_at": None})
    storage.add("checkpoints", {"id": "cp-2", "name": "Lab", "deleted_at": None})

    assert len(storage.get_active_checkpoints()) == 2
    assert storage.get_by_id("checkpoints", "cp-1")["name"] == "Lobby"

    storage.update("checkpoints", "cp-1", {"name": "Main Lobby"})
    assert storage.get_by_id("checkpoints", "cp-1")["name"] == "Main Lobby"

    storage.soft_delete_checkpoint("cp-1")
    active = storage.get_active_checkpoints()
    assert len(active) == 1
    assert active[0]["id"] == "cp-2"
    assert storage.get_by_id("checkpoints", "cp-1")["name"].endswith("_removed")


def test_concurrent_adds_across_instances_do_not_lose_updates(tmp_path):
    """Multiple JSONStorage instances targeting the same directory must share a lock."""
    num_threads = 10
    per_thread = 10
    errors = []

    def worker(tid: int):
        try:
            local_storage = JSONStorage(data_dir=str(tmp_path))
            for idx in range(per_thread):
                local_storage.add("activity_logs", {"id": f"{tid}-{idx}"})
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=worker, args=(t,)) for t in range(num_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert not errors
    records = JSONStorage(data_dir=str(tmp_path)).load("activity_logs")
    assert len(records) == num_threads * per_thread


def test_admin_settings_singleton(tmp_path):
    storage = JSONStorage(data_dir=str(tmp_path))
    settings = storage.load_admin_settings()
    assert settings["admin_timezone"] == "Asia/Seoul"

    settings["qr_refresh_interval"] = 900
    storage.save_admin_settings(settings)
    reloaded = storage.load_admin_settings()
    assert reloaded["qr_refresh_interval"] == 900
