"""A válaszok feldolgozása."""

from datetime import date

import pytest

from custom_components.mohu_hulladeknaptar.sources.mohu_budapest import (
    parse_schedule,
    waste_types,
)

from .conftest import results, row


@pytest.mark.parametrize(
    ("label", "expected"),
    [
        ("Kommunális", {"communal"}),
        ("Kommunális Szelektív", {"communal", "selective"}),
        ("Zöld", {"green"}),
        ("Kerti zöldhulladék", {"green"}),
        ("Konyhai zöld- és élelmiszerhulladék", {"bio"}),
        ("Konyhai zöld- és élelmiszerhulladék Kommunális", {"bio", "communal"}),
        ("Konyhai zöld- és élelmiszerhulladék Zöld", {"bio", "green"}),
        ("Lomtalanítás", {"other"}),
        ("", set()),
    ],
)
def test_waste_types(label, expected):
    assert waste_types(label) == expected


def test_parse_schedule():
    day = date(2027, 1, 4)
    page = results(
        [row(day, "Kommunális"), row(day, "Szelektív"), "<tr><td>x</td><td>nincs</td></tr>",
         row(date(2027, 1, 6), "Kommunális", "Konyhai zöld- és élelmiszerhulladék")]
    )
    assert parse_schedule(page) == {
        day: {"communal", "selective"},
        date(2027, 1, 6): {"communal", "bio"},
    }
    assert parse_schedule('<div class="alert">Nincs találat</div>') == {}
