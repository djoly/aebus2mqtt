import logging
from can.message import Message
from aebus2mqtt.j1939_message import J1939Message
from aebus2mqtt.fault_status_reduced_message_handler import FaultStatusReducedMessageHandler
from aebus2mqtt.enum.fault_type import FaultType
from aebus2mqtt.enum.fault_severity import FaultSeverity
from aebus2mqtt.battery_data_store import BatteryDataStore

logger = logging.getLogger(__name__)

def test_can_handle():
    logger = logging.getLogger(__name__)
    time = 1715987139
    data_store = BatteryDataStore()
    handler =FaultStatusReducedMessageHandler(logger, data_store)
    assert handler.can_handle(J1939Message(Message(arbitration_id=0x19F00783, data=[ 0, 0, 0, 0, 0, 0, 0, 0], timestamp=time))) is True
    assert handler.can_handle(J1939Message(Message(arbitration_id=0x19F00780, data=[ 0, 0, 0, 0, 0, 0, 0, 0], timestamp=time))) is True
    assert handler.can_handle(J1939Message(Message(arbitration_id=0x19F00683, data=[ 0, 0, 0, 0, 0, 0, 0, 0], timestamp=time))) is False


def test_sets_battery_fault_data_to_empty_if_no_faults_reported():
    logger = logging.getLogger(__name__)
    time = 1715987139
    data_store = BatteryDataStore()
    handler =FaultStatusReducedMessageHandler(logger, data_store)

    handler.handle_message(J1939Message(Message(arbitration_id=0x19F00783, data=[ 0, 0, 0, 0, 0, 0, 0, 0], timestamp=time)))

    assert_battery_data(data_store, 0x83,"faults", {
        "timestamp": time,
        "faults": []
    })

def test_one_fault():
    logger = logging.getLogger(__name__)
    time = 1715987139
    data_store = BatteryDataStore()
    handler =FaultStatusReducedMessageHandler(logger, data_store)

    handler.handle_message(J1939Message(Message(arbitration_id=0x19F00783, data=[ 1, 1, 0, 0, 0, 0, 0, 0], timestamp=time)))

    assert_battery_data(data_store, 0x83,"faults", {
        "timestamp": time,
        "faults": [
            { "type": FaultType.LOW_MODULE_VOLTAGE, "severity": FaultSeverity.RECOVERY }
        ]
    })

def test_four_faults():
    logger = logging.getLogger(__name__)
    time = 1715987139
    data_store = BatteryDataStore()
    handler =FaultStatusReducedMessageHandler(logger, data_store)

    handler.handle_message(J1939Message(Message(arbitration_id=0x19F00783, data=[ 1, 1, 4, 2, 9, 2, 13, 3], timestamp=time)))

    assert_battery_data(data_store, 0x83,"faults", {
        "timestamp": time,
        "faults": [
            {"type": FaultType.LOW_MODULE_VOLTAGE, "severity": FaultSeverity.RECOVERY},
            {"type": FaultType.HIGH_BLOCK_TEMPERATURE, "severity": FaultSeverity.WARNING},
            {"type": FaultType.BMS_BOARD_TEMPERATURE, "severity": FaultSeverity.WARNING},
            {"type": FaultType.HIGH_TEMPERATURE_CHARGE_FAULT, "severity": FaultSeverity.FAULT}
        ]
    })



def assert_battery_data(data_store: BatteryDataStore, source_address: int, path: str, expected):
    assert source_address in data_store.data.keys()
    assert path in data_store.data[source_address]
    assert data_store.data[source_address][path] == expected
