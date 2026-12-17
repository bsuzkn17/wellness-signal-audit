import pytest

from wsa.keyed import format_value, matches, parse_annotations


def test_parse_sentence_range_brackets_table_heading():
    text = ("On stress, 31%<!--v:a.b:.0%--> of players; 2<!--v:c:.0%-->\u20134%<!--v:d:.0%-->; "
            "(3.5%<!--v:e:.1%--> [\u22121.5<!--v:f:.1%-->, 7.9<!--v:g:.1%-->])\n"
            "| Mood | 0.42<!--v:h:.2f--> |\n## Heading with 49<!--v:i:d--> players\n"
            "**31%<!--v:a.b:.0%-->** and [31%<!--v:a.b:.0%-->](#x)")
    keyed, ignored, errors = parse_annotations(text)
    assert errors == []
    assert [(k.token, k.key) for k in keyed][:7] == [
        ("31%", "a.b"), ("2", "c"), ("4%", "d"), ("3.5%", "e"),
        ("\u22121.5", "f"), ("7.9", "g"), ("0.42", "h")]
    assert len(keyed) == 10
    assert keyed[0].line == 1 and keyed[7].line == 3


def test_parse_thousands_separator():
    keyed, _, errors = parse_annotations("17,008<!--v:k:,d--> days")
    assert errors == [] and keyed[0].token == "17,008"


def test_parse_ignore_marker_range_and_reason():
    _, ignored, errors = parse_annotations(
        "5.3\u20137.5%<!--v-ignore: reviewer check--> across seeds")
    assert errors == [] and ignored[0].token == "5.3\u20137.5%"
    assert ignored[0].reason == "reviewer check"


def test_parse_errors():
    for bad in ["31% <!--v:k:.0%-->", "word<!--v:k:.0%-->",
                "5%<!--v-ignore:  -->", "5%<!--v:k-->"]:
        assert parse_annotations(bad)[2], bad
    errs = parse_annotations("x\n31% <!--v:k:.0%-->")[2]
    assert any("comment must follow the number directly" in e and "line 2" in e
               for e in errs)


def test_format_and_match():
    assert format_value(0.30612, ".0%") == "31%"
    assert format_value(17008.0, ",d") == "17,008"
    assert matches("\u22121.5", -0.0147, ".1%")      # range shorthand: no % in doc
    assert matches("3.5", 0.0350, ".1%") and matches("8.9%", 0.0889, ".1%")
    assert matches("0.86", 0.8564, ".2f") and not matches("0.86", 0.3342, ".2f")
    assert not matches("1.5", -0.0147, ".1%")          # sign matters
    assert matches("17,008", 17008, ",d")


def test_integer_format_rejects_non_integer():
    with pytest.raises(ValueError):
        format_value(15.4, "d")
