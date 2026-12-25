from datetime import date, time
from typing import Optional
from copy import deepcopy

from models import Booking, Block, ApiResult
from storage import InMemoryStorage
from validators import InputValidator
from availability import AvailabilityChecker


class BookingService:

    def __init__(
        self,
        storage: Optional[InMemoryStorage] = None
    ):
        self._storage = (
            storage if storage is not None
            else InMemoryStorage()
        )

    # API-01. Получение списка парковочных мест
    def list_places(self) -> ApiResult:

        return ApiResult(
            True,
            "OK",
            "Список парковочных мест получен.",
            deepcopy(self._storage.list_places())
        )

    # API-02. Проверка доступности
    def check_availability(
        self,
        place_id: str,
        day: date,
        start: time,
        end: time
    ) -> ApiResult:

        validation = InputValidator.validate_interval(
            place_id, day, start, end
        )

        if not validation.success:
            return validation

        place = self._storage.get_place(place_id)

        if place is None:
            return ApiResult(
                False,
                "NOT_FOUND",
                f"Парковочное место {place_id} не найдено."
            )

        records = self._storage.get_active_records(
            place_id, day
        )

        return AvailabilityChecker.check_availability(
            start, end, records
        )

    # Вспомогательный метод проверки полномочий
    def _check_user(
        self,
        user_id: str,
        required_role: str
    ) -> ApiResult:

        validation = InputValidator.validate_id(
            user_id, "user_id"
        )

        if not validation.success:
            return validation

        user = self._storage.get_user(user_id)

        if user is None:
            return ApiResult(
                False,
                "NOT_FOUND",
                "Пользователь не найден."
            )

        if user.role_id != required_role:
            return ApiResult(
                False,
                "FORBIDDEN",
                "Недостаточно полномочий."
            )

        return ApiResult(
            True,
            "OK",
            "Полномочия подтверждены.",
            user
        )

    # API-03. Создание бронирования
    def create_booking(
        self,
        user_id: str,
        place_id: str,
        day: date,
        start: time,
        end: time
    ) -> ApiResult:

        permission = self._check_user(
            user_id, "DRIVER"
        )

        if not permission.success:
            return permission

        availability = self.check_availability(
            place_id, day, start, end
        )

        if not availability.success:
            return availability

        booking = Booking(
            booking_id=self._storage.new_booking_id(),
            user_id=user_id,
            place_id=place_id,
            day=day,
            start=start,
            end=end
        )

        self._storage.add_booking(booking)

        return ApiResult(
            True,
            "CREATED",
            f"Бронирование {booking.booking_id} создано. "
            f"Место: {place_id}. "
            f"Дата: {day:%d.%m.%Y}. "
            f"Интервал: {start:%H:%M}–{end:%H:%M}.",
            deepcopy(booking)
        )

    # API-04. Отмена бронирования
    def cancel_booking(
        self,
        user_id: str,
        booking_id: str
    ) -> ApiResult:

        permission = self._check_user(
            user_id, "DRIVER"
        )

        if not permission.success:
            return permission

        validation = InputValidator.validate_id(
            booking_id, "booking_id"
        )

        if not validation.success:
            return validation

        booking = self._storage.get_booking(booking_id)

        if booking is None:
            return ApiResult(
                False,
                "NOT_FOUND",
                "Бронирование не найдено."
            )

        if booking.user_id != user_id:
            return ApiResult(
                False,
                "FORBIDDEN",
                "Нельзя отменить чужое бронирование."
            )

        if booking.cancelled:
            return ApiResult(
                False,
                "ALREADY_CANCELLED",
                "Бронирование уже отменено."
            )

        self._storage.cancel_booking(booking_id)

        return ApiResult(
            True,
            "CANCELLED",
            f"Бронирование {booking_id} отменено.",
            deepcopy(booking)
        )

    # API-05. Блокировка парковочного места
    def block_place(
        self,
        user_id: str,
        place_id: str,
        day: date,
        start: time,
        end: time
    ) -> ApiResult:

        permission = self._check_user(
            user_id, "ADMIN"
        )

        if not permission.success:
            return permission

        availability = self.check_availability(
            place_id, day, start, end
        )

        if not availability.success:
            return availability

        block = Block(
            block_id=self._storage.new_block_id(),
            user_id=user_id,
            place_id=place_id,
            day=day,
            start=start,
            end=end
        )

        self._storage.add_block(block)

        return ApiResult(
            True,
            "BLOCKED",
            f"Место {place_id} заблокировано. "
            f"ID: {block.block_id}. "
            f"Дата: {day:%d.%m.%Y}. "
            f"Интервал: {start:%H:%M}–{end:%H:%M}.",
            deepcopy(block)
        )

    # Дополнительная операция просмотра записей
    def list_records(self) -> ApiResult:

        records = (
            self._storage.list_bookings()
            + self._storage.list_blocks()
        )

        return ApiResult(
        True,
        "OK",
        "Список записей получен.",
        deepcopy(records)
        )