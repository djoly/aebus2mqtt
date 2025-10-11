from .n2k_message_handler import N2KMessageHandler
from .enum.pgn import PGN
import struct

class BatteryStatsReducedMessageHandler(N2KMessageHandler):

    def _get_pgn(self) -> PGN:
        return PGN.BAT_STATS_REDUCED
    

    def handle_data(self, source_address: int, timestamp: float, data: bytearray):

        (
            battery_current,
            block_cell_temp,
            bms_temp,
            soc,
            soh,
            max_cell_voltage,
            min_call_voltage,
            avg_cell_voltage,
            battery_terminal_voltage
        ) = struct.unpack("<ibbbbhhhi", data)

        stats = {
            "timestamp": timestamp,
            "battery_current": battery_current,
            "block_cell_temp": block_cell_temp,
            "bms_temp": bms_temp,
            "soc": soc,
            "soh": soh,
            "max_cell_voltage": max_cell_voltage,
            "min_cell_voltage": min_call_voltage,
            "avg_cell_voltage": avg_cell_voltage,
            "battery_terminal_voltage": battery_terminal_voltage
        }

        self._battery_data.set_battery_data(source_address, "stats", stats)