from datetime import datetime, date, time

from booking_service import BookingService


DRIVER_ID = "DRIVER-01"
ADMIN_ID = "ADMIN-01"


class ConsoleUI:

    def __init__(self):
        self._service = BookingService()
        self._user_id = DRIVER_ID

    @staticmethod
    def print_header(title):
        print("\n" + "=" * 60)
        print(title.center(60))
        print("=" * 60)

    @staticmethod
    def print_result(result):
        symbol = "+" if result.success else "-"
        print(f"\n[{symbol}] {result.code}")
        print(result.message)

    @staticmethod
    def ask_date():
        while True:
            value = input("Дата (ДД.ММ.ГГГГ): ").strip()

            if value.lower() == "q":
                return None

            try:
                return datetime.strptime(
                    value, "%d.%m.%Y"
                ).date()

            except ValueError:
                print("Некорректный формат даты.")

    @staticmethod
    def ask_time(prompt):
        while True:
            value = input(prompt).strip()

            if value.lower() == "q":
                return None

            try:
                return datetime.strptime(
                    value, "%H:%M"
                ).time()

            except ValueError:
                print("Некорректный формат времени.")

    def ask_interval(self):

        place_id = input(
            "Парковочное место: "
        ).strip().upper()

        if place_id.lower() == "q":
            return None

        day = self.ask_date()

        if day is None:
            return None

        start = self.ask_time(
            "Время начала (ЧЧ:ММ): "
        )

        if start is None:
            return None

        end = self.ask_time(
            "Время окончания (ЧЧ:ММ): "
        )

        if end is None:
            return None

        return place_id, day, start, end

    # Просмотр парковочных мест
    def show_places(self):

        self.print_header("Парковочные места")

        result = self._service.list_places()

        if not result.success:
            self.print_result(result)
            return

        print(f"{'Место':<12}{'Зона':<15}")
        print("-" * 27)

        for place in result.data:
            print(
                f"{place.place_id:<12}"
                f"{place.zone:<15}"
            )

    # Проверка доступности места
    def check_availability(self):

        self.print_header("Проверка доступности")

        self.show_places()

        interval = self.ask_interval()

        if interval is None:
            return

        result = self._service.check_availability(
            *interval
        )

        self.print_result(result)

    # Просмотр доступности всех мест
    def show_availability(self):

        self.print_header("Доступность парковочных мест")

        day = self.ask_date()

        if day is None:
            return

        start = self.ask_time(
            "Время начала (ЧЧ:ММ): "
        )

        if start is None:
            return

        end = self.ask_time(
            "Время окончания (ЧЧ:ММ): "
        )

        if end is None:
            return

        places = self._service.list_places()

        if not places.success:
            self.print_result(places)
            return

        print(f"\n{'Место':<10}{'Статус':<20}")
        print("-" * 30)

        for place in places.data:

            result = self._service.check_availability(
                place.place_id, day, start, end
            )

            if result.code == "VALIDATION_ERROR":
                self.print_result(result)
                return

            status = (
                "Свободно" if result.success
                else "Недоступно"
            )

            print(f"{place.place_id:<10}{status:<20}")

    # Создание бронирования
    def create_booking(self):

        self.print_header("Создание бронирования")

        self.show_places()

        interval = self.ask_interval()

        if interval is None:
            return

        result = self._service.create_booking(
            self._user_id, *interval
        )

        self.print_result(result)

    # Отмена бронирования
    def cancel_booking(self):

        self.print_header("Отмена бронирования")

        booking_id = input(
            "Идентификатор бронирования: "
        ).strip().upper()

        result = self._service.cancel_booking(
            self._user_id, booking_id
        )

        self.print_result(result)

    # Блокировка парковочного места
    def block_place(self):

        self.print_header("Блокировка места")

        self.show_places()

        interval = self.ask_interval()

        if interval is None:
            return

        result = self._service.block_place(
            self._user_id, *interval
        )

        self.print_result(result)

    # Просмотр записей
    def show_records(self):

        self.print_header("Записи системы")

        result = self._service.list_records()

        if not result.success:
            self.print_result(result)
            return

        if not result.data:
            print("Записей нет.")
            return

        for record in result.data:

            if hasattr(record, "booking_id"):
                record_id = record.booking_id
                kind = "Бронирование"
            else:
                record_id = record.block_id
                kind = "Блокировка"

            status = (
                "Отменена" if record.cancelled
                else "Активна"
            )

            print(
                f"{record_id} | "
                f"{kind} | "
                f"{record.user_id} | "
                f"{record.place_id} | "
                f"{record.day:%d.%m.%Y} | "
                f"{record.start:%H:%M}–"
                f"{record.end:%H:%M} | "
                f"{status}"
            )

    # Переключение учебной роли
    def switch_role(self):

        if self._user_id == DRIVER_ID:
            self._user_id = ADMIN_ID
        else:
            self._user_id = DRIVER_ID

        print(
            f"Текущий пользователь: {self._user_id}"
        )

    # Основное меню
    def run(self):

        while True:

            self.print_header("ParkSpace")

            role = (
                "Водитель"
                if self._user_id == DRIVER_ID
                else "Администратор"
            )

            print(f"Текущая роль: {role}")
            print(f"Пользователь: {self._user_id}")

            print("\n1. Список парковочных мест")
            print("2. Проверить доступность места")
            print("3. Доступность всех мест")
            print("4. Создать бронирование")
            print("5. Отменить бронирование")
            print("6. Заблокировать место")
            print("7. Просмотреть записи")
            print("8. Переключить роль")
            print("0. Выход")

            choice = input(
                "\nВыберите действие: "
            ).strip()

            if choice == "1":
                self.show_places()

            elif choice == "2":
                self.check_availability()

            elif choice == "3":
                self.show_availability()

            elif choice == "4":
                self.create_booking()

            elif choice == "5":
                self.cancel_booking()

            elif choice == "6":
                self.block_place()

            elif choice == "7":
                self.show_records()

            elif choice == "8":
                self.switch_role()

            elif choice == "0":
                print("До свидания!")
                break

            else:
                print("Неизвестный пункт меню.")


if __name__ == "__main__":
    app = ConsoleUI()
    app.run()