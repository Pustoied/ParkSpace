from datetime import datetime, date, time, timedelta
from typing import List, Union

from models import Booking, Block, ApiResult


BOOKING_BUFFER_MINUTES = 10


class AvailabilityChecker:

    @staticmethod
    def _intervals_overlap(
        s1: time,
        e1: time,
        s2: time,
        e2: time
    ) -> bool:

        base_day = date(2000, 1, 1)

        start1 = datetime.combine(base_day, s1)
        end1 = datetime.combine(base_day, e1)

        start2 = datetime.combine(base_day, s2)
        end2 = datetime.combine(base_day, e2)

        buffer = timedelta(minutes=BOOKING_BUFFER_MINUTES)

        return (
            start1 < end2 + buffer
            and start2 < end1 + buffer
        )

    @staticmethod
    def _conflict_result(
        record: Union[Booking, Block]
    ) -> ApiResult:

        kind = (
            "бронирование"
            if isinstance(record, Booking)
            else "блокировка"
        )

        return ApiResult(
            False,
            "CONFLICT",
            f"Обнаружен конфликт: {kind} "
            f"{record.start:%H:%M}–{record.end:%H:%M}. "
            f"Необходим промежуток не менее "
            f"{BOOKING_BUFFER_MINUTES} минут."
        )

    
    @staticmethod
    def check_availability(
        start: time,
        end: time,
        records: List[Union[Booking, Block]]
    ) -> ApiResult:

        for record in records:

            if AvailabilityChecker._intervals_overlap(
                start,
                end,
                record.start,
                record.end
            ):
                return AvailabilityChecker._conflict_result(
                    record
                )

        return ApiResult(
            True,
            "AVAILABLE",
            "Парковочное место доступно."
        )