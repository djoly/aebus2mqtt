from can.message import Message
from aebus2mqtt.j1939_message import J1939Message

def test_pgn_126980_shutdown_info():

    m = J1939Message(message=Message(arbitration_id=0x15F00480))

    assert m.get_priority() == 5
    assert m.get_reserved_bit() == 0
    assert m.get_data_page() == 1
    assert m.get_pdu_format() == 0xF0
    assert m.get_pdu_specific() == 0x04
    assert m.get_source_address() == 0x80
    assert m.get_pgn() == 0x1F004
    assert m.is_broadcast_message() is True
    assert m.is_addressible_message() is False

def test_pgn_59904_iso_request():
    """
    This CAN ID has a PDU Format less than 240, so it is addressible.
    """
    m = J1939Message(message=Message(arbitration_id=0x18EA8081))

    assert m.get_priority() == 6
    assert m.get_reserved_bit() == 0
    assert m.get_data_page() == 0
    assert m.get_pdu_format() == 0xEA # 236
    assert m.get_pdu_specific() == 0x80
    assert m.get_source_address() == 0x81
    assert m.get_pgn() == 59904
    assert m.is_broadcast_message() is False
    assert m.is_addressible_message() is True


 