from enum import Enum

class FaultSeverity(Enum):

    NORMAL = 0
    RECOVERY = 1
    WARNING = 2
    FAULT = 3

    @classmethod
    def value_of(cls, value):
        return FaultSeverity(value) if value in cls._value2member_map_ else FaultSeverity.NORMAL
