from enum import IntEnum

class FaultType(IntEnum):

    UNKNOWN = 0
    LOW_MODULE_VOLTAGE = 1
    HIGH_MODULE_VOLTAGE = 2
    LOW_BLOCK_TEMPERATURE = 3
    HIGH_BLOCK_TEMPERATURE = 4
    HIGH_DISCHARGE_CURRENT = 5
    HIGH_CHARGE_CURRENT = 6
    LOAD_QUALIFICATION_FAILED = 7
    BLOWN_FUSE = 8
    BMS_BOARD_TEMPERATURE = 9
    LOW_TEMPERATURE_CHARGE_FAULT = 10
    HARDWARE_FAULT = 11
    RELAY_FAULT = 12
    HIGH_TEMPERATURE_CHARGE_FAULT = 13

    @classmethod
    def value_of(cls, value):
        return FaultType(value) if value in cls._value2member_map_ else FaultType.UNKNOWN
