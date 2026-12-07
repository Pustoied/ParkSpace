# Программный интерфейс ParkSpace

## Компонент

BookingService (CMP-02).

## Операции API

| ID | Метод | Назначение |
|---|---|---|
| API-01 | list_places() | Получение списка мест |
| API-02 | check_availability(place_id, day, start, end) | Проверка доступности |
| API-03 | create_booking(user_id, place_id, day, start, end) | Создание бронирования |
| API-04 | cancel_booking(user_id, booking_id) | Отмена бронирования |
| API-05 | block_place(user_id, place_id, day, start, end) | Блокировка места |
| API-06 | list_records() | Просмотр записей системы |

