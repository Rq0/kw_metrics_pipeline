import math
from datetime import datetime
import random

__all__ = ("PhotovoltaicSimulator",)


class NoiseGenerator:
    cached_noise_time = 0
    cached_noise = 0
    _start = 12
    _end = 17
    _t_five_minutes = 5 / 60

    @classmethod
    def get(cls, t: float) -> float:
        if not (cls._start < t < cls._end):
            cls.cached_noise = 0
        elif (t - cls.cached_noise_time) > cls._t_five_minutes:
            cls.cached_noise_time = t
            cls.cached_noise = random.uniform(-0.1, 0.1)
        return cls.cached_noise


class PhotovoltaicSimulator:
    max_power_kw: float = 3.25
    sunrise_start = 6
    sunrise_end = 8
    sunset_start = 20
    sunset_end = 21
    round_digits = 3

    @classmethod
    def get_pv_value_kw(cls, event_datetime: datetime) -> float:
        t = event_datetime.hour + event_datetime.minute / 60 + event_datetime.second / 3600
        if not (cls.sunrise_start < t < cls.sunset_end):
            return 0.0
        if cls.sunrise_start < t <= cls.sunrise_end:
            return round((0.15 * t - 0.9), cls.round_digits)
        if cls.sunset_start <= t < cls.sunset_end:
            return round(0.2 * (cls.sunset_end - t), cls.round_digits)

        day_length = cls.sunset_start - cls.sunrise_end
        normalized_time = (t - cls.sunrise_end) / day_length
        base = math.sin(math.pi * normalized_time)
        y_delta = 0.3
        noise = NoiseGenerator.get(t)
        offset = y_delta - 0.1 * ((t - cls.sunrise_end) / day_length)
        return round((cls.max_power_kw - y_delta) * base + noise + offset, cls.round_digits)
