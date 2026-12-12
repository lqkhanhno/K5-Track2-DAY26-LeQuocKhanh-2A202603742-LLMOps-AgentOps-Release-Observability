from lab.canary import StickyRouter


def test_open_ticket_survives_ramp():
    router = StickyRouter()
    key = next(str(i) for i in range(1000) if 5 <= router.bucket(str(i)) < 25)
    for percent in (5, 25, 50):
        router.set_percent(percent)
        assert router.assign(key) == "stable"
    router.end_session(key)
    assert router.assign(key) == "canary"


def test_abort_drains_only_open_canaries():
    router = StickyRouter()
    router.set_percent(100)
    for key in ("z", "a", "b"):
        assert router.assign(key) == "canary"
    router.end_session("b")
    assert router.abort() == ["a", "z"]
    router.set_percent(100)
    assert router.assign("b") == "stable"
    assert router.assign("a") == "canary"
