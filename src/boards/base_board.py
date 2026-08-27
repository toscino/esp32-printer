"""
src/boards/base_board.py
Abstract base interface for target boards (Matrix vs Touch-LCD).
"""

class BaseBoard:
    def init_hardware(self):
        """Initialize onboard peripherals (displays, sensors, buttons)."""
        pass

    def flash_board_id(self, count: int = 3):
        """Visual display of the unique board MAC / identifier."""
        pass

    def indicate_wifi_connecting(self, step: int):
        """Visual animation for Wi-Fi connection in progress."""
        pass

    def indicate_wifi_connected(self):
        """Visual indication when Wi-Fi is established."""
        pass

    def indicate_printing(self):
        """Visual indication while transmitting print job."""
        pass

    def indicate_success(self):
        """Visual indication when print job completes successfully."""
        pass

    def indicate_error(self, message: str = ""):
        """Visual indication when an error occurs."""
        pass

    def indicate_standby(self):
        """Visual indication when returning to standby mode."""
        pass

    def check_triggers(self) -> bool:
        """Poll physical triggers (touch, button, double-tap). Returns True if print requested."""
        return False
