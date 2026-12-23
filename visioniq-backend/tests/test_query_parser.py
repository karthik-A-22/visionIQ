import pytest

from app.services.query_parser import parse_query
from app.services.time_format import format_timestamp


def test_finds_person_in_a_question():
    parsed = parse_query("When does a person enter the room?")

    assert parsed.labels == ["person"]
    assert parsed.moment == "start"
    assert parsed.ignored_terms == []


def test_plural_and_unknown_words():
    parsed = parse_query("Find moments where dogs are running")

    assert parsed.labels == ["dog"]
    assert parsed.ignored_terms == ["running"]


def test_colour_is_ignored_but_reported():
    parsed = parse_query("Show me scenes containing a red car")

    assert parsed.labels == ["car"]
    assert parsed.ignored_terms == ["red"]


def test_synonyms_map_to_labels():
    assert parse_query("any vehicle?").labels == ["car"]
    assert parse_query("people walking").labels == ["person"]


def test_multi_word_label_beats_single_word():
    assert parse_query("who has a cell phone").labels == ["cell phone"]
    assert parse_query("two smartphones").labels == ["cell phone"]


def test_leaving_words_switch_to_end_moment():
    assert parse_query("when does the person leave").moment == "end"


def test_several_labels_without_duplicates():
    assert parse_query("a dog, a cat and another dog").labels == ["dog", "cat"]


def test_nothing_searchable():
    parsed = parse_query("what is the meaning of life")
    assert parsed.labels == []


@pytest.mark.parametrize(
    ("seconds", "expected"),
    [(5, "0:05"), (125.9, "2:05"), (3725, "1:02:05"), (0, "0:00")],
)
def test_format_timestamp(seconds, expected):
    assert format_timestamp(seconds) == expected