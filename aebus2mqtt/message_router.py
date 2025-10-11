"""
Routes CAN messages as they are received.
"""
from typing import List
from logging import Logger
from can.listener import Listener
from can.message import Message
from .j1939_message import J1939Message
from .j1939_message_handler import J1939MessageHandler

class MessageRouter(Listener):

    """The is an implementation of can.listener.Listener. It is registered
with the can.Notifier class in the implementing code.

Messages are handled by the on_message_received method, where they are routed to
a supported handler, if one exists.
"""

    _logger: Logger

    def __init__(self, logger: Logger, message_handlers: List[J1939MessageHandler]):
        self._logger = logger
        self._message_handlers = message_handlers

    def on_message_received(self, msg: Message) -> None:

        j1939_message = J1939Message(msg)
        for handler in self._message_handlers:
            if handler.can_handle(j1939_message):
                handler.handle_message(j1939_message)

    def on_error(self, exc: Exception) -> None:
        self._logger.error(msg = "MessageHandler encountered an exception.", exc_info = exc)
    