# UI 미리보기 썸네일(D004) 받기 — 크기 한도는 받는 도중에 지킨다.
import workers.thumbnail_worker as tw
from workers.thumbnail_worker import ThumbnailWorker


class _Raw:
    def __init__(self, size):
        self.size = size
        self.asked = []

    def read(self, amt, decode_content):
        self.asked.append(amt)
        return b"x" * min(amt, self.size)


class _Res:
    def __init__(self, size):
        self.raw = _Raw(size)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass

    def raise_for_status(self):
        pass


def _run(monkeypatch, sizes):
    responses = [_Res(s) for s in sizes]
    monkeypatch.setattr(tw.requests, "get", lambda url, **kw: responses.pop(0))
    w = ThumbnailWorker("id", [f"https://t/{i}.jpg" for i in range(len(sizes))])
    got = {"ready": [], "failed": []}
    w.thumb_ready.connect(lambda _i, data: got["ready"].append(len(data)))
    w.failed.connect(lambda _i, reason: got["failed"].append(reason))
    w.run()
    return got


def test_too_large_is_skipped_without_reading_all(monkeypatch):
    got = _run(monkeypatch, [ThumbnailWorker.MAX_BYTES * 4])
    assert got == {"ready": [], "failed": ["response too large"]}


def test_falls_back_to_next_candidate(monkeypatch):
    got = _run(monkeypatch, [ThumbnailWorker.MAX_BYTES + 1, 1000])
    assert got["ready"] == [1000]
