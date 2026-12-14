import unittest
from datetime import date, time

from booking_service import BookingService


class TestAvailability(unittest.TestCase):

    def setUp(self):
        self.service = BookingService()
        self.day = date(2026, 12, 10)

        result = self.service.create_booking(
            "DRIVER-01",
            "A-01",
            self.day,
            time(10, 0),
            time(11, 0)
        )

        self.assertTrue(result.success)

    # 1. Пересечение интервалов
    def test_overlap(self):
        result = self.service.check_availability(
            "A-01", self.day,
            time(10, 30), time(11, 30)
        )

        self.assertFalse(result.success)
        self.assertEqual(result.code, "CONFLICT")

    # 2. Промежуток 0 минут
    def test_zero_buffer(self):
        result = self.service.check_availability(
            "A-01", self.day,
            time(11, 0), time(12, 0)
        )

        self.assertFalse(result.success)
        self.assertEqual(result.code, "CONFLICT")

    # 3. Промежуток 5 минут
    def test_five_minutes(self):
        result = self.service.check_availability(
            "A-01", self.day,
            time(11, 5), time(12, 5)
        )

        self.assertFalse(result.success)
        self.assertEqual(result.code, "CONFLICT")

    # 4. Промежуток 9 минут
    def test_nine_minutes(self):
        result = self.service.check_availability(
            "A-01", self.day,
            time(11, 9), time(12, 9)
        )

        self.assertFalse(result.success)
        self.assertEqual(result.code, "CONFLICT")

    # 5. Промежуток ровно 10 минут
    def test_exactly_ten_minutes(self):
        result = self.service.check_availability(
            "A-01", self.day,
            time(11, 10), time(12, 10)
        )

        self.assertTrue(result.success)
        self.assertEqual(result.code, "AVAILABLE")

    # 6. Интервал до существующего бронирования
    def test_before_booking(self):
        result = self.service.check_availability(
            "A-01", self.day,
            time(9, 0), time(9, 50)
        )

        self.assertTrue(result.success)
        self.assertEqual(result.code, "AVAILABLE")

    # 7. Другое парковочное место
    def test_another_place(self):
        result = self.service.check_availability(
            "A-02", self.day,
            time(10, 0), time(11, 0)
        )

        self.assertTrue(result.success)
        self.assertEqual(result.code, "AVAILABLE")

    # 8. Конфликт с административной блокировкой
    def test_block_conflict(self):
        block = self.service.block_place(
            "ADMIN-01", "B-01", self.day,
            time(10, 0), time(11, 0)
        )

        self.assertTrue(block.success)

        result = self.service.check_availability(
            "B-01", self.day,
            time(11, 5), time(12, 5)
        )

        self.assertFalse(result.success)
        self.assertEqual(result.code, "CONFLICT")


class TestValidation(unittest.TestCase):

    def setUp(self):
        self.service = BookingService()
        self.day = date(2026, 12, 10)

    # 9. Отсутствие идентификатора места
    def test_empty_place(self):
        result = self.service.check_availability(
            "", self.day,
            time(10, 0), time(11, 0)
        )

        self.assertFalse(result.success)
        self.assertEqual(
            result.code, "VALIDATION_ERROR"
        )

    # 10. Несуществующее место
    def test_unknown_place(self):
        result = self.service.check_availability(
            "Z-99", self.day,
            time(10, 0), time(11, 0)
        )

        self.assertFalse(result.success)
        self.assertEqual(result.code, "NOT_FOUND")

    # 11. Окончание раньше начала
    def test_invalid_interval(self):
        result = self.service.check_availability(
            "A-01", self.day,
            time(12, 0), time(10, 0)
        )

        self.assertFalse(result.success)
        self.assertEqual(
            result.code, "VALIDATION_ERROR"
        )

    # 12. Начало и окончание совпадают
    def test_equal_times(self):
        result = self.service.check_availability(
            "A-01", self.day,
            time(10, 0), time(10, 0)
        )

        self.assertFalse(result.success)
        self.assertEqual(
            result.code, "VALIDATION_ERROR"
        )

    # 13. Отсутствие даты
    def test_missing_date(self):
        result = self.service.check_availability(
            "A-01", None,
            time(10, 0), time(11, 0)
        )

        self.assertFalse(result.success)
        self.assertEqual(
            result.code, "VALIDATION_ERROR"
        )


class TestBookingOperations(unittest.TestCase):

    def setUp(self):
        self.service = BookingService()
        self.day = date(2026, 12, 10)

    def create_booking(self):
        return self.service.create_booking(
            "DRIVER-01", "A-01", self.day,
            time(10, 0), time(11, 0)
        )

    # 14. Успешное создание бронирования
    def test_create_booking(self):
        result = self.create_booking()

        self.assertTrue(result.success)
        self.assertEqual(result.code, "CREATED")
        self.assertEqual(
            result.data.booking_id, "B-001"
        )

    # 15. Отмена бронирования
    def test_cancel_booking(self):
        booking = self.create_booking()
        self.assertTrue(booking.success)

        result = self.service.cancel_booking(
            "DRIVER-01",
            booking.data.booking_id
        )

        self.assertTrue(result.success)
        self.assertEqual(result.code, "CANCELLED")
        self.assertTrue(result.data.cancelled)

    # 16. Повторная отмена
    def test_already_cancelled(self):
        booking = self.create_booking()
        self.assertTrue(booking.success)

        self.service.cancel_booking(
            "DRIVER-01",
            booking.data.booking_id
        )

        result = self.service.cancel_booking(
            "DRIVER-01",
            booking.data.booking_id
        )

        self.assertFalse(result.success)
        self.assertEqual(
            result.code, "ALREADY_CANCELLED"
        )

    # 17. Несуществующее бронирование
    def test_booking_not_found(self):
        result = self.service.cancel_booking(
            "DRIVER-01", "B-999"
        )

        self.assertFalse(result.success)
        self.assertEqual(result.code, "NOT_FOUND")

    # 18. Освобождение места после отмены
    def test_availability_after_cancel(self):
        booking = self.create_booking()
        self.assertTrue(booking.success)

        cancelled = self.service.cancel_booking(
            "DRIVER-01",
            booking.data.booking_id
        )

        self.assertTrue(cancelled.success)

        result = self.service.check_availability(
            "A-01", self.day,
            time(10, 0), time(11, 0)
        )

        self.assertTrue(result.success)
        self.assertEqual(result.code, "AVAILABLE")


class TestPermissions(unittest.TestCase):

    def setUp(self):
        self.service = BookingService()
        self.day = date(2026, 12, 10)

    # 19. Водитель не может блокировать место
    def test_driver_cannot_block(self):
        result = self.service.block_place(
            "DRIVER-01", "A-01", self.day,
            time(10, 0), time(11, 0)
        )

        self.assertFalse(result.success)
        self.assertEqual(result.code, "FORBIDDEN")

    # 20. Администратор может блокировать место
    def test_admin_can_block(self):
        result = self.service.block_place(
            "ADMIN-01", "A-01", self.day,
            time(10, 0), time(11, 0)
        )

        self.assertTrue(result.success)
        self.assertEqual(result.code, "BLOCKED")

    # 21. Неизвестный пользователь
    def test_unknown_user(self):
        result = self.service.create_booking(
            "UNKNOWN", "A-01", self.day,
            time(10, 0), time(11, 0)
        )

        self.assertFalse(result.success)
        self.assertEqual(result.code, "NOT_FOUND")


class TestDataOperations(unittest.TestCase):

    def setUp(self):
        self.service = BookingService()
        self.day = date(2026, 12, 10)

    # 22. Получение списка парковочных мест
    def test_list_places(self):
        result = self.service.list_places()

        self.assertTrue(result.success)
        self.assertEqual(result.code, "OK")
        self.assertEqual(len(result.data), 6)

    # 23. Получение списка записей
    def test_list_records(self):
        booking = self.service.create_booking(
            "DRIVER-01", "A-01", self.day,
            time(10, 0), time(11, 0)
        )

        block = self.service.block_place(
            "ADMIN-01", "B-01", self.day,
            time(10, 0), time(11, 0)
        )

        self.assertTrue(booking.success)
        self.assertTrue(block.success)

        result = self.service.list_records()

        self.assertTrue(result.success)
        self.assertEqual(len(result.data), 2)

    # 24. Бронирование на другую дату
    def test_another_day(self):
        booking = self.service.create_booking(
            "DRIVER-01", "A-01", self.day,
            time(10, 0), time(11, 0)
        )

        self.assertTrue(booking.success)

        result = self.service.check_availability(
            "A-01", date(2026, 12, 11),
            time(10, 0), time(11, 0)
        )

        self.assertTrue(result.success)
        self.assertEqual(result.code, "AVAILABLE")


class TestExtendedAvailability(unittest.TestCase):

    def setUp(self):
        self.service = BookingService()
        self.day = date(2026, 12, 10)

    def prepare_booking(self):
        result = self.service.create_booking(
            "DRIVER-01",
            "A-01",
            self.day,
            time(10, 0),
            time(11, 0)
        )

        self.assertTrue(result.success)
        return result

    # TC-25. Промежуток 11 минут
    def test_eleven_minutes(self):

        self.prepare_booking()

        result = self.service.check_availability(
            "A-01",
            self.day,
            time(11, 11),
            time(12, 11)
        )

        self.assertTrue(result.success)
        self.assertEqual(result.code, "AVAILABLE")

    # TC-26. Промежуток 9 минут до бронирования
    def test_nine_minutes_before(self):

        self.prepare_booking()

        result = self.service.check_availability(
            "A-01",
            self.day,
            time(9, 0),
            time(9, 51)
        )

        self.assertFalse(result.success)
        self.assertEqual(result.code, "CONFLICT")

    # TC-27. Промежуток 10 минут после блокировки
    def test_exact_buffer_after_block(self):

        block = self.service.block_place(
            "ADMIN-01",
            "A-01",
            self.day,
            time(10, 0),
            time(11, 0)
        )

        self.assertTrue(block.success)

        result = self.service.check_availability(
            "A-01",
            self.day,
            time(11, 10),
            time(12, 10)
        )

        self.assertTrue(result.success)
        self.assertEqual(result.code, "AVAILABLE")

    # TC-28. Отказ не создаёт лишнюю бронь
    def test_failed_booking_no_changes(self):

        self.prepare_booking()

        before = len(
            self.service.list_records().data
        )

        result = self.service.create_booking(
            "DRIVER-01",
            "A-01",
            self.day,
            time(10, 30),
            time(11, 30)
        )

        after = len(
            self.service.list_records().data
        )

        self.assertFalse(result.success)
        self.assertEqual(result.code, "CONFLICT")
        self.assertEqual(before, after)

    # TC-29. Отказ не создаёт блокировку
    def test_failed_block_no_changes(self):

        self.prepare_booking()

        before = len(
            self.service.list_records().data
        )

        result = self.service.block_place(
            "ADMIN-01",
            "A-01",
            self.day,
            time(10, 0),
            time(11, 0)
        )

        after = len(
            self.service.list_records().data
        )

        self.assertFalse(result.success)
        self.assertEqual(result.code, "CONFLICT")
        self.assertEqual(before, after)

    # TC-30. Некорректный тип даты
    def test_invalid_date_type(self):

        result = self.service.check_availability(
            "A-01",
            "10.12.2026",
            time(10, 0),
            time(11, 0)
        )

        self.assertFalse(result.success)
        self.assertEqual(
            result.code,
            "VALIDATION_ERROR"
        )

class TestDataEncapsulation(unittest.TestCase):

    def setUp(self):
        self.service = BookingService()
        self.day = date(2026, 12, 10)

    # TC-31. Проверка инкапсуляции данных
    def test_booking_data_encapsulation(self):

        result = self.service.create_booking(
            "DRIVER-01",
            "A-01",
            self.day,
            time(10, 0),
            time(11, 0)
        )

        self.assertTrue(result.success)

        # Попытка изменить возвращённый объект
        result.data.cancelled = True

        availability = self.service.check_availability(
            "A-01",
            self.day,
            time(10, 0),
            time(11, 0)
        )

        self.assertFalse(availability.success)

        self.assertEqual(
            availability.code,
            "CONFLICT"
        )

if __name__ == "__main__":
    unittest.main()

    