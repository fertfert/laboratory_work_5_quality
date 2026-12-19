"""Проверка правил бронирования без базы данных."""

from datetime import datetime

import pytest

from app.service import book_room


def at(hm: str) -> datetime:
    return datetime.fromisoformat(f"2030-01-15T{hm}")


def snapshot(repo) -> list[tuple]:
    """Копируем значения, чтобы заметить и изменение существующей брони."""
    return [
        (b.id, b.room_id, b.organizer, b.start_time, b.end_time)
        for b in repo.added
    ]


@pytest.mark.unit
def test_success(room, fake_rooms, fake_bookings):
    start, end = at("10:00"), at("11:00")
    created = book_room(room.id, "Анна", start, end, fake_rooms, fake_bookings)

    assert fake_bookings.added == [created]
    assert created.room_id == room.id
    assert created.organizer == "Анна"
    assert (created.start_time, created.end_time) == (start, end)


@pytest.mark.unit
def test_missing_room(fake_rooms, fake_bookings):
    before = snapshot(fake_bookings)

    with pytest.raises(LookupError):
        book_room(999, "Анна", at("10:00"), at("11:00"), fake_rooms, fake_bookings)

    assert snapshot(fake_bookings) == before


@pytest.mark.unit
@pytest.mark.parametrize("start, end", [("10:00", "10:00"), ("11:00", "10:00")])
def test_invalid_interval(room, fake_rooms, fake_bookings, start, end):
    before = snapshot(fake_bookings)

    with pytest.raises(ValueError):
        book_room(room.id, "Анна", at(start), at(end), fake_rooms, fake_bookings)

    assert snapshot(fake_bookings) == before


@pytest.mark.unit
@pytest.mark.parametrize(
    "start, end, allowed",
    [
        ("09:00", "10:00", True),
        ("11:00", "12:00", True),
        ("09:30", "10:30", False),
        ("10:30", "11:30", False),
        ("10:00", "11:00", False),
        ("09:00", "12:00", False),
        ("10:15", "10:45", False),
        ("09:00", "10:01", False),
        ("10:59", "12:00", False),
    ],
)
def test_overlap(room, fake_rooms, fake_bookings, start, end, allowed):
    original = book_room(
        room.id, "Анна", at("10:00"), at("11:00"), fake_rooms, fake_bookings
    )
    before = snapshot(fake_bookings)
    start, end = at(start), at(end)

    if allowed:
        created = book_room(room.id, "Борис", start, end, fake_rooms, fake_bookings)
        assert fake_bookings.added == [original, created]
        assert (created.start_time, created.end_time) == (start, end)
    else:
        with pytest.raises(ValueError):
            book_room(room.id, "Борис", start, end, fake_rooms, fake_bookings)
        assert snapshot(fake_bookings) == before
