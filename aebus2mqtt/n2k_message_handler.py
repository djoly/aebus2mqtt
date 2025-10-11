from abc import ABCMeta, abstractmethod
from logging import Logger
from .j1939_message_handler import J1939MessageHandler
from .j1939_message import J1939Message
from .battery_data_store import BatteryDataStore

class N2KMessageHandler(J1939MessageHandler, metaclass=ABCMeta):

    def __init__(self, logger: Logger, battery_data: BatteryDataStore):
        self._logger = logger
        self._battery_data = battery_data
        self._message_contexts = {}

    def _get_message_context(self, message: J1939Message) -> dict:
        """Get or create the message context for the CAN message"""

        if message.get_can_id() not in self._message_contexts.keys():
            self._message_contexts[message.get_can_id()] = {
                'messages': [],
                'timestamp': message.get_timestamp(),
                'sequence_number': 0,
                'packet_size': -1,
                'data': [],
                'last_frame_number': -1,
                'canid': message.get_can_id()
            }

        return self._message_contexts[message.get_can_id()]

    def handle_message(self, message: J1939Message):

        message_context = self._get_message_context(message)

        data = message.get_data()
        
        sequence_number = data[0] >> 5 # left 3 bits
        frame_number = data[0] & 0x1F  # right 5 bits
        
        # If this is the first frame, reset the message context.
        if (frame_number is 0):
            message_context['messages'] = [message]
            message_context['timestamp'] = message.get_timestamp()
            message_context['data'] = []
            message_context['last_sequence_number'] = sequence_number
            message_context['packet_size'] = data[1]
            message_context['last_frame_number'] = frame_number
            message_context['data'] = data[2:8] # The first frame has six data bytes
        else:
            # If we receive a different sequence number, skip the message. We'll try again on the next sequence of messages.
            if sequence_number != message_context['last_sequence_number']:
                return
            
            # If the frames are received out of order, skip them. We'll try again at the next frame 0.
            if frame_number - message_context['last_frame_number'] is not 1:
                return
            
            message_context['messages'].append(message)
            message_context['last_frame_number'] = frame_number

            bytecount = len(message_context['data'])

            for byte in data[1:8]:
                if bytecount < message_context['packet_size']:
                    message_context['data'].append(byte)
                    bytecount += 1
                
            if bytecount == message_context['packet_size']:
                self.handle_data(message.get_source_address(), message_context['timestamp'], message_context['data'])





        


