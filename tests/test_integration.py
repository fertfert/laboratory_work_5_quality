"""Проверка сохранения брони в PostgreSQL."""

from datetime import datetime

import pytest
from sqlalchemy import select

from app.models import Booking, Room
from app.repositories import BookingRepository, RoomRepository
from app.service import book_room


@pytest.mark.integration
def test_booking_persisted(db_session):
    room = Room(name="Тест", capacity=4)
    db_session.add(room)
    db_session.flush()

    start = datetime(2030, 1, 15, 10)
    end = datetime(2030, 1, 15, 11)
    rooms = RoomRepository(db_session)
    bookings = BookingRepository(db_session)
    created = book_room(room.id, "Анна", start, end, rooms, bookings)

    assert created.id is not None
    # Читаем значения из таблицы, чтобы не получить объект из кеша сессии.
    stmt = select(Booking.room_id, Booking.start_time, Booking.end_time).where(
        Booking.id == created.id
    )
    assert tuple(db_session.execute(stmt).one()) == (room.id, start, end)
