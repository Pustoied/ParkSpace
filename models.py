from dataclasses import dataclass
from datetime import date, time
from typing import Any


@dataclass
class Role:
    role_id: str
    name: str


@dataclass
class User:
    user_id: str
    username: str
    role_id: str


@dataclass
class ParkingPlace:
    place_id: str
    zone: str


@dataclass
class Booking:
    booking_id: str
    user_id: str
    place_id: str
    day: date
    start: time
    end: time
    cancelled: bool = False


@dataclass
class Block:
    block_id: str
    user_id: str
    place_id: str
    day: date
    start: time
    end: time
    cancelled: bool = False


@dataclass
class ApiResult:
    success: bool
    code: str
    message: str
    data: Any = None