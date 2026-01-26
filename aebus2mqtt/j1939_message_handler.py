from abc import ABCMeta, abstractmethod
from .j1939_message import J1939Message
from logging import Logger
from .enum.pgn import PGN
from .battery_data_store import BatteryDataStore
import time

class J1939MessageHandler(metaclass=ABCMeta):

    def __init__(self, logger: Logger, battery_data: BatteryDataStore):
        self._logger = logger
        self._battery_data = battery_data

    def handle_message(self, message: J1939Message):

        if (message.get_pgn() != self._get_pgn()):
            raise ValueError(f"Handler handles messages with PGN {self._get_pgn}, but got message with PGN {message.get_pgn()}")

        self.handle_data(message._source_address, message._timestamp, message.get_data())
        self._battery_data.last_update_time = time.time()

    def can_handle(self, message: J1939Message) -> bool:
        return message.get_pgn() == self._get_pgn()

    @abstractmethod
    def handle_data(self, source_address: int, timestamp: float, data: bytearray):
        pass

    @abstractmethod
    def _get_pgn(self) -> PGN:
        pass
