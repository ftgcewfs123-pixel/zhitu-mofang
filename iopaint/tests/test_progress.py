from iopaint.progress import report, set_progress_callback


def test_progress_callback_is_optional():
    seen = []
    set_progress_callback(lambda message, percent: seen.append((message, percent)))
    report("正在下载", 15)
    report(None, 40)
    assert seen == [("正在下载", 15), (None, 40)]
    set_progress_callback(None)
    report("ignored", 1)
    assert len(seen) == 2
