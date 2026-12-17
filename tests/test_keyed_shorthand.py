from wsa.keyed import check_text


def test_shorthand_rejected_outside_ranges():
    for text in ("Share 31<!--v:k:.0%--> players", "31<!--v:k:.0%--> of 49 \u2013 x"):
        r = check_text(text, {"k": 0.31}, {})
        assert r.ok is False
        assert r.verified == 0
        assert len(r.errors) == 1
        assert "allowed only as a range start or an interval bound" in r.errors[0]


def test_shorthand_allowed_in_ranges_and_intervals():
    cases = [
        ("2<!--v:a:.0%-->\u20134%<!--v:b:.0%-->", {"a": 0.02, "b": 0.04}),
        ("[\u22121.5<!--v:lo:.1%-->, 7.9<!--v:hi:.1%-->]", {"lo": -0.015, "hi": 0.079}),
        ("3.5<!--v:mn:.1%-->\u20138.9%<!--v:mx:.1%-->", {"mn": 0.035, "mx": 0.089}),
    ]
    for text, reg in cases:
        r = check_text(text, reg, {})
        assert r.ok is True, (text, r)
        assert r.verified == len(reg)


def test_percent_token_unaffected():
    assert check_text("Share 31%<!--v:k:.0%--> x", {"k": 0.31}, {}).ok is True
