from datetime import datetime, date, time, timedelta
from typing import List, Dict, Optional, Tuple

BOOKING_BUFFER_MINUTES = 10

class Booking:
    """Запись брони или блокировки места."""

    def __init__(self, booking_id: int, place: str, day: date,
                 start: time, end: time, kind: str = "booking",
                 owner: str = "user"):
        self.id = booking_id
        self.place = place
        self.day = day
        self.start = start
        self.end = end
        self.kind = kind          
        self.owner = owner        
        self.cancelled = False

    def __repr__(self) -> str:
        status = "отменена" if self.cancelled else "активна"
        kind = "бронь" if self.kind == "booking" else "блокировка"
        return (f"[{self.id}] {self.place} | {self.day.strftime('%d.%m.%Y')} "
                f"| {self.start.strftime('%H:%M')}–{self.end.strftime('%H:%M')} "
                f"| {kind} | {status}")


class ParkSpace:
    """Хранилище мест и броней + бизнес-логика."""

    def __init__(self):
        self.places: List[Dict[str, str]] = [
            {"id": "A-01", "zone": "Зона A"},
            {"id": "A-02", "zone": "Зона A"},
            {"id": "A-03", "zone": "Зона A"},
            {"id": "B-01", "zone": "Зона B"},
            {"id": "B-02", "zone": "Зона B"},
            {"id": "C-01", "zone": "Зона C"},
        ]
        self.bookings: List[Booking] = []
        self._next_id = 1


    def _new_id(self) -> int:
        bid = self._next_id
        self._next_id += 1
        return bid

    @staticmethod
    def _intervals_overlap(s1: time, e1: time, s2: time, e2: time) -> bool:
        """Проверка пересечения интервалов с буфером 10 минут."""

        base_day = date(2000, 1, 1)

        start1 = datetime.combine(base_day, s1)
        end1 = datetime.combine(base_day, e1)

        start2 = datetime.combine(base_day, s2)
        end2 = datetime.combine(base_day, e2)

        buffer = timedelta(minutes=BOOKING_BUFFER_MINUTES)

        return start1 < end2 + buffer and start2 < end1 + buffer

    def _place_exists(self, place_id: str) -> bool:
        return any(p["id"] == place_id for p in self.places)

    def _active_records_for(self, place_id: str, day: date) -> List[Booking]:
        return [b for b in self.bookings
                if b.place == place_id and b.day == day and not b.cancelled]

 

    def check_availability(self, place_id: str, day: date,
                           start: time, end: time) -> Tuple[bool, str]:
     

        if not place_id or day is None or start is None or end is None:
            return False, "Заполните все обязательные поля (место, дата, начало, конец)."

        if not self._place_exists(place_id):
            return False, f"Место {place_id} не найдено."

        if end <= start:
            return False, "Время окончания должно быть позже времени начала."

        for rec in self._active_records_for(place_id, day):
            if self._intervals_overlap(start, end, rec.start, rec.end):
                kind = "бронь" if rec.kind == "booking" else "блокировка"
                return False, (f"Конфликт интервалов ({kind} "
               f"{rec.start.strftime('%H:%M')}–"
               f"{rec.end.strftime('%H:%M')}). "
               f"Необходим промежуток не менее "
               f"{BOOKING_BUFFER_MINUTES} минут.")

        return True, "Место доступно."

    def create_booking(self, place_id: str, day: date,
                       start: time, end: time) -> Tuple[bool, str]:
        ok, msg = self.check_availability(place_id, day, start, end)
        if not ok:
            return False, msg
        rec = Booking(self._new_id(), place_id, day, start, end,
                      kind="booking", owner="user")
        self.bookings.append(rec)
        return True, (f"Бронь создана: {rec.place}, "
                      f"{rec.day.strftime('%d.%m.%Y')}, "
                      f"{rec.start.strftime('%H:%M')}–{rec.end.strftime('%H:%M')}. ID={rec.id}")

    def cancel_booking(self, booking_id: int) -> Tuple[bool, str]:
        for rec in self.bookings:
            if rec.id == booking_id and rec.kind == "booking" and not rec.cancelled:
                rec.cancelled = True
                return True, f"Бронь ID={booking_id} отменена."
        return False, "Бронь не найдена или уже отменена."

    def block_place(self, place_id: str, day: date,
                    start: time, end: time) -> Tuple[bool, str]:
        if not self._place_exists(place_id):
            return False, f"Место {place_id} не найдено."
        if end <= start:
            return False, "Время окончания должно быть позже времени начала."
        for rec in self._active_records_for(place_id, day):
            if self._intervals_overlap(start, end, rec.start, rec.end):
                return False, ("Конфликт с существующей записью. "
               f"Необходим промежуток не менее "
               f"{BOOKING_BUFFER_MINUTES} минут. "
               "Выберите другой интервал.")
        rec = Booking(self._new_id(), place_id, day, start, end,
                      kind="block", owner="admin")
        self.bookings.append(rec)
        return True, f"Место {place_id} заблокировано (ID={rec.id})."

    def list_places(self, day: Optional[date] = None,
                    start: Optional[time] = None,
                    end: Optional[time] = None) -> List[Tuple[str, str, str]]:
        """
        Возвращает список (id, зона, статус) для отображения.
        Если day/start/end не заданы — статус не вычисляется.
        """
        result = []
        for p in self.places:
            status = "—"
            if day and start and end:
                ok, _ = self.check_availability(p["id"], day, start, end)
                status = "свободно" if ok else "занято"
            result.append((p["id"], p["zone"], status))
        return result



def parse_date(s: str) -> Optional[date]:
    try:
        return datetime.strptime(s.strip(), "%d.%m.%Y").date()
    except ValueError:
        return None


def parse_time(s: str) -> Optional[time]:
    for fmt in ("%H:%M", "%H.%M"):
        try:
            return datetime.strptime(s.strip(), fmt).time()
        except ValueError:
            continue
    return None


def print_header(title: str) -> None:
    line = "=" * 60
    print("\n" + line)
    print(title.center(60))
    print(line)


def print_places(app: ParkSpace, day: Optional[date] = None,
                 start: Optional[time] = None,
                 end: Optional[time] = None) -> None:
    print(f"{'Место':<8}{'Зона':<12}{'Статус':<12}")
    print("-" * 32)
    for pid, zone, status in app.list_places(day, start, end):
        print(f"{pid:<8}{zone:<12}{status:<12}")


def ask_date(prompt: str = "Дата (ДД.ММ.ГГГГ): ") -> Optional[date]:
    while True:
        s = input(prompt).strip()
        if s.lower() in ("q", "quit", "exit"):
            return None
        d = parse_date(s)
        if d:
            return d
        print("  ! Неверный формат даты. Пример: 20.11.2026")


def ask_time(prompt: str) -> Optional[time]:
    while True:
        s = input(prompt).strip()
        if s.lower() in ("q", "quit", "exit"):
            return None
        t = parse_time(s)
        if t:
            return t
        print("  ! Неверный формат времени. Пример: 10:30")


def menu_create_booking(app: ParkSpace) -> None:
    print_header("Создание брони")
    print_places(app)
    place = input("Место (например, A-01): ").strip().upper()
    day = ask_date()
    if day is None:
        return
    start = ask_time("Время начала (ЧЧ:ММ): ")
    if start is None:
        return
    end = ask_time("Время окончания (ЧЧ:ММ): ")
    if end is None:
        return
    ok, msg = app.create_booking(place, day, start, end)
    print(("\n  ✓ " if ok else "\n  ✗ ") + msg)


def menu_cancel_booking(app: ParkSpace) -> None:
    print_header("Отмена брони")
    active = [b for b in app.bookings if b.kind == "booking" and not b.cancelled]
    if not active:
        print("Активных броней нет.")
        return
    for b in active:
        print(b)
    try:
        bid = int(input("Введите ID брони для отмены: ").strip())
    except ValueError:
        print("  ! Нужно ввести число.")
        return
    ok, msg = app.cancel_booking(bid)
    print(("\n  ✓ " if ok else "\n  ✗ ") + msg)


def menu_check_availability(app: ParkSpace) -> None:
    print_header("Просмотр доступности")
    day = ask_date()
    if day is None:
        return
    start = ask_time("Время начала (ЧЧ:ММ): ")
    if start is None:
        return
    end = ask_time("Время окончания (ЧЧ:ММ): ")
    if end is None:
        return
    print()
    print_places(app, day, start, end)


def menu_block_place(app: ParkSpace) -> None:
    print_header("Блокировка места (администратор)")
    print_places(app)
    place = input("Место для блокировки: ").strip().upper()
    day = ask_date()
    if day is None:
        return
    start = ask_time("Время начала блокировки: ")
    if start is None:
        return
    end = ask_time("Время окончания блокировки: ")
    if end is None:
        return
    ok, msg = app.block_place(place, day, start, end)
    print(("\n  ✓ " if ok else "\n  ✗ ") + msg)


def menu_show_all(app: ParkSpace) -> None:
    print_header("Все записи")
    if not app.bookings:
        print("Записей нет.")
        return
    for b in app.bookings:
        print(b)


def main() -> None:
    app = ParkSpace()
    app.create_booking("A-01", date(2026, 11, 20), time(10, 0), time(11, 0))
    app.block_place("B-01", date(2026, 11, 20), time(9, 0), time(12, 0))

    while True:
        print_header("ParkSpace — бронирование парковочного места")
        print("1. Показать доступность мест на интервал")
        print("2. Создать бронь")
        print("3. Отменить бронь")
        print("4. Заблокировать место (администратор)")
        print("5. Показать все записи")
        print("0. Выход")
        choice = input("\nВыберите пункт: ").strip()

        if choice == "1":
            menu_check_availability(app)
        elif choice == "2":
            menu_create_booking(app)
        elif choice == "3":
            menu_cancel_booking(app)
        elif choice == "4":
            menu_block_place(app)
        elif choice == "5":
            menu_show_all(app)
        elif choice == "0":
            print("До свидания!")
            break
        else:
            print("  ! Неизвестный пункт меню.")



def run_tests() -> None:
    print_header("Запуск тестов")
    app = ParkSpace()

    ok1, msg1 = app.create_booking("A-01", date(2026, 11, 20),
                                   time(10, 0), time(11, 0))
    print("Тест 1 (корректный):", "OK" if ok1 else "FAIL", "—", msg1)

    ok2, msg2 = app.create_booking("A-01", date(2026, 11, 20),
                                   time(10, 30), time(11, 30))
    print("Тест 2 (ошибочный):",
          "OK (ожидался отказ)" if not ok2 else "FAIL (бронь не должна создаваться)",
          "—", msg2)

    ok3, msg3 = app.create_booking("A-02", date(2026, 11, 20),
                                   time(12, 0), time(11, 0))
    print("Тест 3 (неверный интервал):",
          "OK (ожидался отказ)" if not ok3 else "FAIL", "—", msg3)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        run_tests()
    else:
        main()