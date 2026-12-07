from datetime import date
from typing import List, Optional, Union

from models import Role, User, ParkingPlace, Booking, Block


class InMemoryStorage:

    def __init__(self):
        # Роли пользователей
        self._roles = {
            "DRIVER": Role("DRIVER", "Водитель"),
            "ADMIN": Role("ADMIN", "Администратор")
        }

        # Учебные пользователи
        self._users = {
            "DRIVER-01": User(
                "DRIVER-01", "Водитель", "DRIVER"
            ),
            "ADMIN-01": User(
                "ADMIN-01", "Администратор", "ADMIN"
            )
        }

        # Парковочные места
        self._places = {
            "A-01": ParkingPlace("A-01", "Зона A"),
            "A-02": ParkingPlace("A-02", "Зона A"),
            "A-03": ParkingPlace("A-03", "Зона A"),
            "B-01": ParkingPlace("B-01", "Зона B"),
            "B-02": ParkingPlace("B-02", "Зона B"),
            "C-01": ParkingPlace("C-01", "Зона C")
        }

        # Бронирования и блокировки
        self._bookings: List[Booking] = []
        self._blocks: List[Block] = []

        # Счётчики идентификаторов
        self._next_booking_id = 1
        self._next_block_id = 1

    def get_user(self, user_id: str) -> Optional[User]:
        return self._users.get(user_id)

    def get_role(self, role_id: str) -> Optional[Role]:
        return self._roles.get(role_id)

    def get_place(
        self, place_id: str
    ) -> Optional[ParkingPlace]:
        return self._places.get(place_id)

    def list_places(self) -> List[ParkingPlace]:
        return list(self._places.values())

    def new_booking_id(self) -> str:
        booking_id = f"B-{self._next_booking_id:03d}"
        self._next_booking_id += 1
        return booking_id

    def new_block_id(self) -> str:
        block_id = f"BL-{self._next_block_id:03d}"
        self._next_block_id += 1
        return block_id

    def add_booking(self, booking: Booking) -> None:
        self._bookings.append(booking)

    def add_block(self, block: Block) -> None:
        self._blocks.append(block)

    def get_booking(
        self, booking_id: str
    ) -> Optional[Booking]:

        for booking in self._bookings:
            if booking.booking_id == booking_id:
                return booking

        return None

    def cancel_booking(self, booking_id: str) -> bool:
        booking = self.get_booking(booking_id)

        if booking is None:
            return False

        booking.cancelled = True
        return True

    def list_bookings(self) -> List[Booking]:
        return list(self._bookings)

    def list_blocks(self) -> List[Block]:
        return list(self._blocks)

    def get_active_records(
        self, place_id: str, day: date
    ) -> List[Union[Booking, Block]]:

        records = self._bookings + self._blocks

        return [
            record for record in records
            if record.place_id == place_id
            and record.day == day
            and not record.cancelled
        ]