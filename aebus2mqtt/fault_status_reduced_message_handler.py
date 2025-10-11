from .j1939_message import J1939Message
from .j1939_message_handler import J1939MessageHandler
from .enum.pgn import PGN
from .enum.fault_type import FaultType
from .enum.fault_severity import FaultSeverity
import struct

class FaultStatusReducedMessageHandler(J1939MessageHandler):

    """Handles the AEBus Fault Status Reduced message"""

    def _get_pgn(self) -> PGN:
        return PGN.FAULT_STATS_REDUCED
    

    def handle_data(self, source_address: int, timestamp: float, data: bytearray):

        (
            fault1_type, fault1_severity,
            fault2_type, fault2_severity,
            fault3_type, fault3_severity,
            fault4_type, fault4_severity
         ) = struct.unpack("<bbbbbbbb", data)
        
        faults = []

        if (fault1_type > 0): faults.append({
            "type": FaultType.value_of(fault1_type),
            "severity": FaultSeverity.value_of(fault1_severity)
        })
            
        if (fault2_type > 0): faults.append({
            "type": FaultType.value_of(fault2_type),
            "severity": FaultSeverity.value_of(fault2_severity)
        })
            
        if (fault3_type > 0): faults.append({
            "type": FaultType.value_of(fault3_type),
            "severity": FaultSeverity.value_of(fault3_severity)
        })
            
        if (fault4_type > 0): faults.append({
            "type": FaultType.value_of(fault4_type),
            "severity": FaultSeverity.value_of(fault4_severity)
        })

        self._battery_data.set_battery_data(source_address, "faults", {
            "timestamp": timestamp,
            "faults": faults
        })
