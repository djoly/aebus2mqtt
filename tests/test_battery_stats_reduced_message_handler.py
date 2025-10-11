import logging
from can.message import Message
from aebus2mqtt.j1939_message import J1939Message
from aebus2mqtt.battery_data_store import BatteryDataStore
from aebus2mqtt.battery_stats_reduced_message_handler import BatteryStatsReducedMessageHandler

def test_can_handle():

    logger = logging.getLogger(__name__)
    time = 1715987139
    data_store = BatteryDataStore()
    handler =BatteryStatsReducedMessageHandler(logger, data_store)

    assert handler.can_handle(J1939Message(Message(arbitration_id=0x19F00680, data=[ 0, 0, 0, 0, 0, 0, 0, 0], timestamp=time))) is True
    assert handler.can_handle(J1939Message(Message(arbitration_id=0x19F00681, data=[ 0, 0, 0, 0, 0, 0, 0, 0], timestamp=time))) is True
    assert handler.can_handle(J1939Message(Message(arbitration_id=0x19F00780, data=[ 0, 0, 0, 0, 0, 0, 0, 0], timestamp=time))) is False


def test_ordered_messages():

    logger = logging.getLogger(__name__)
    time = 1715987139
    data_store = BatteryDataStore()
    handler =BatteryStatsReducedMessageHandler(logger, data_store)

    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE0,0x12,0xEF,0xFF,0xFF,0xFF,0x14,0x19])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE1,0x41,0x64,0xD9,0x0C,0xD8,0x0C,0xD8])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE2,0x0C,0x8A,0xCD,0x00,0x00,0xFF,0xFF])))

    assert_battery_data(data_store, 0x81, "stats", {
        "timestamp": time,
        "battery_current": -17,
        "block_cell_temp": 20,
        "bms_temp": 25,
        "soc": 65,
        "soh": 100,
        "max_cell_voltage": 3289,
        "min_cell_voltage": 3288,
        "avg_cell_voltage": 3288,
        "battery_terminal_voltage": 52618
    })

def test_new_messages_update_existing_data():

    logger = logging.getLogger(__name__)
    time = 1715987139
    data_store = BatteryDataStore()
    handler =BatteryStatsReducedMessageHandler(logger, data_store)

    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE0,0x12,0xEF,0xFF,0xFF,0xFF,0x14,0x19])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE1,0x41,0x64,0xD9,0x0C,0xD8,0x0C,0xD8])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE2,0x0C,0x8A,0xCD,0x00,0x00,0xFF,0xFF])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time+1, data = [0xE0,0x12,0xEF,0xFF,0xFF,0xFF,0x14,0x19])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time+1, data = [0xE1,0x40,0x64,0xD9,0x0C,0xD8,0x0C,0xD8])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time+1, data = [0xE2,0x0C,0x8A,0xCD,0x00,0x00,0xFF,0xFF])))

    assert_battery_data(data_store, 0x81, "stats", {
        "timestamp": time+1,
        "battery_current": -17,
        "block_cell_temp": 20,
        "bms_temp": 25,
        "soc": 64,
        "soh": 100,
        "max_cell_voltage": 3289,
        "min_cell_voltage": 3288,
        "avg_cell_voltage": 3288,
        "battery_terminal_voltage": 52618
    })


def test_intermixed_messages():

    logger = logging.getLogger(__name__)
    time = 1715987139
    data_store = BatteryDataStore()
    handler =BatteryStatsReducedMessageHandler(logger, data_store)

    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00680, timestamp = time, data = [0xA0,0x12,0xEF,0xFF,0xFF,0xFF,0x14,0x19])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE0,0x12,0xEF,0xFF,0xFF,0xFF,0x14,0x19])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE1,0x41,0x64,0xD9,0x0C,0xD8,0x0C,0xD8])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00680, timestamp = time, data = [0xA1,0x41,0x64,0xD9,0x0C,0xD8,0x0C,0xD8])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00680, timestamp = time, data = [0xA2,0x0C,0x8A,0xCD,0x00,0x00,0xFF,0xFF])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE2,0x0C,0x8A,0xCD,0x00,0x00,0xFF,0xFF])))

    assert_battery_data(data_store, 0x80, "stats", {
        "timestamp": time,
        "battery_current": -17,
        "block_cell_temp": 20,
        "bms_temp": 25,
        "soc": 65,
        "soh": 100,
        "max_cell_voltage": 3289,
        "min_cell_voltage": 3288,
        "avg_cell_voltage": 3288,
        "battery_terminal_voltage": 52618
    })

    assert_battery_data(data_store, 0x81, "stats", {
        "timestamp": time,
        "battery_current": -17,
        "block_cell_temp": 20,
        "bms_temp": 25,
        "soc": 65,
        "soh": 100,
        "max_cell_voltage": 3289,
        "min_cell_voltage": 3288,
        "avg_cell_voltage": 3288,
        "battery_terminal_voltage": 52618
    })

def test_unordered_frames():

    logger = logging.getLogger(__name__)
    time = 1715987139
    data_store = BatteryDataStore()
    handler =BatteryStatsReducedMessageHandler(logger, data_store)

    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE0,0x12,0xEF,0xFF,0xFF,0xFF,0x14,0x19])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE2,0x0C,0x8A,0xCD,0x00,0x00,0xFF,0xFF])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE1,0x41,0x64,0xD9,0x0C,0xD8,0x0C,0xD8])))

    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xA0,0x12,0xEF,0xFF,0xFF,0xFF,0x14,0x19])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xA1,0x41,0x64,0xD9,0x0C,0xD8,0x0C,0xD8])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xA2,0x0C,0x8A,0xCD,0x00,0x00,0xFF,0xFF])))

    assert_battery_data(data_store, 0x81, "stats", {
        "timestamp": time,
        "battery_current": -17,
        "block_cell_temp": 20,
        "bms_temp": 25,
        "soc": 65,
        "soh": 100,
        "max_cell_voltage": 3289,
        "min_cell_voltage": 3288,
        "avg_cell_voltage": 3288,
        "battery_terminal_voltage": 52618
    })

def test_unordered_sequence_number():

    logger = logging.getLogger(__name__)
    time = 1715987139
    data_store = BatteryDataStore()
    handler =BatteryStatsReducedMessageHandler(logger, data_store)

    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE0,0x12,0xEF,0xFF,0xFF,0xFF,0x14,0x19])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xA0,0x12,0xEF,0xFF,0xFF,0xFF,0x14,0x19])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE1,0x41,0x64,0xD9,0x0C,0xD8,0x0C,0xD8])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xA1,0x41,0x64,0xD9,0x0C,0xD8,0x0C,0xD8])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xE2,0x0C,0x8A,0xCD,0x00,0x00,0xFF,0xFF])))
    handler.handle_message(J1939Message(Message(arbitration_id = 0x19F00681, timestamp = time, data = [0xA2,0x0C,0x8A,0xCD,0x00,0x00,0xFF,0xFF])))

    assert_battery_data(data_store, 0x81, "stats", {
        "timestamp": time,
        "battery_current": -17,
        "block_cell_temp": 20,
        "bms_temp": 25,
        "soc": 65,
        "soh": 100,
        "max_cell_voltage": 3289,
        "min_cell_voltage": 3288,
        "avg_cell_voltage": 3288,
        "battery_terminal_voltage": 52618
    })

def assert_battery_data(data_store: BatteryDataStore, source_address: int, path: str, expected):
    assert source_address in data_store.data.keys()
    assert path in data_store.data[source_address]
    assert data_store.data[source_address][path] == expected
    
