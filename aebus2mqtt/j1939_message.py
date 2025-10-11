from can.message import Message

EIGHT_BIT_MASK: int = 0b11111111
PGN_BIT_MASK: int = 0b000111111111111111111

class J1939Message():

    """Represents a J1939 CAN message with parsed CAN ID data."""

    _can_id: int
    _data: bytearray
    _timestamp: float
    _source_address: int # bits 0 - 7
    _pgn: int # bits 8 - 25
    _priority: int # bits 26, 27, 28

    # PGN components
    _pdu_specific: int # bits 8 - 15
    _pdu_format: int  # bits 16 - 23
    _data_page: int # bit 24 
    _reserved: int # bit 25

    def __init__(self, message: Message):
        self._can_id = message.arbitration_id
        self._timestamp = message.timestamp
        self._data = message.data
        self._source_address = message.arbitration_id & EIGHT_BIT_MASK
        pgn = message.arbitration_id >> 8 & PGN_BIT_MASK
        self._priority = message.arbitration_id >> 26
        self._pdu_specific = pgn & EIGHT_BIT_MASK
        self._pdu_format = pgn >> 8 & EIGHT_BIT_MASK
        self._data_page = pgn >> 16 & 0b1
        self._reserved = pgn >> 24
        self._pgn = pgn if self._pdu_format >= 240 else pgn & 0x11FF00 

    def get_can_id(self) -> int:
        return self._can_id

    def get_data(self) -> bytearray:
         return self._data
    
    def get_timestamp(self) -> float:
        return self._timestamp

    def get_source_address(self) -> int:
        return self._source_address

    def get_pgn(self) -> int:
        return self._pgn

    def get_priority(self) -> int:
        return self._priority

    def get_pdu_specific(self) -> int:
        return self._pdu_specific

    def get_pdu_format(self) -> int:
        return self._pdu_format

    def get_data_page(self) -> int:
        return self._data_page

    def get_reserved_bit(self) -> int:
        return self._reserved

    def is_broadcast_message(self) -> bool:
        return self._pdu_format >= 240

    def is_addressible_message(self) -> bool:
        return self._pdu_format < 240


        
