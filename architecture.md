# Архитектура ParkSpace

## Архитектурный подход

Многослойная модульная архитектура.

## Компоненты системы
| ID | Компонент | Файл |
|---|---|---|
| CMP-01 | ConsoleUI | ParkSpace.py |
| CMP-02 | BookingService | booking_service.py |
| CMP-03 | AvailabilityChecker | availability.py |
| CMP-04 | InMemoryStorage | storage.py |
| CMP-05 | InputValidator | validators.py |
| CMP-06 | DataModels | models.py |

## Архитектурные слои
Слой представления: ConsoleUI.
Слой прикладной логики: BookingService, AvailabilityChecker, InputValidator.
Слой данных: InMemoryStorage.
Общие модели данных: DataModels.

## Модель данных
Основные сущности:
User — пользователь.
Role — роль пользователя.
ParkingPlace — парковочное место.
Booking — бронирование.
Block — административная блокировка.

