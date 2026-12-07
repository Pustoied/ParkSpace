from datetime import date, time

from models import ApiResult


class InputValidator:

    @staticmethod
    def validate_interval(
        place_id: str,
        day: date,
        start: time,
        end: time
    ) -> ApiResult:

        # Проверка обязательных полей
        if (
            not place_id
            or day is None
            or start is None
            or end is None
        ):
            return ApiResult(
                False,
                "VALIDATION_ERROR",
                "Заполните все обязательные поля."
            )

        # Проверка типов данных
        if (
            not isinstance(place_id, str)
            or not isinstance(day, date)
            or not isinstance(start, time)
            or not isinstance(end, time)
        ):
            return ApiResult(
                False,
                "VALIDATION_ERROR",
                "Некорректный тип входных данных."
            )

        # Проверка идентификатора места
        if not place_id.strip():
            return ApiResult(
                False,
                "VALIDATION_ERROR",
                "Укажите парковочное место."
            )

        # Проверка временного интервала
        if end <= start:
            return ApiResult(
                False,
                "VALIDATION_ERROR",
                "Время окончания должно быть позже времени начала."
            )

        return ApiResult(
            True,
            "VALID",
            "Входные данные корректны."
        )

    @staticmethod
    def validate_id(
        value: str,
        field_name: str
    ) -> ApiResult:

        if not isinstance(value, str) or not value.strip():
            return ApiResult(
                False,
                "VALIDATION_ERROR",
                f"Некорректное поле: {field_name}."
            )

        return ApiResult(
            True,
            "VALID",
            "Идентификатор корректен."
        )