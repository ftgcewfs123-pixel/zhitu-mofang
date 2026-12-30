from iopaint.progress import install_gui_tqdm, report, set_progress_callback


def test_progress_callback_is_optional():
    seen = []
    set_progress_callback(lambda message, percent: seen.append((message, percent)))
    report("正在下载", 15)
    report(None, 40)
    assert seen == [("正在下载", 15), (None, 40)]
    set_progress_callback(None)
    report("ignored", 1)
    assert len(seen) == 2


def test_gui_tqdm_keeps_format_interval():
    import tqdm

    install_gui_tqdm()
    bar = tqdm.tqdm(total=4)
    assert "format_interval" in dir(type(bar))
    text = str(bar)
    bar.update(1)
    bar.close()
    assert "4" in text
