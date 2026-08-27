"""
src/boards/__init__.py
Board Factory to dynamically load the active board.
"""

import src.config as config
from src.boards.base_board import BaseBoard
from src.boards.matrix_board import MatrixBoard
from src.boards.touch_lcd_board import TouchLCDBoard

def get_board() -> BaseBoard:
    board_type = getattr(config, "ACTIVE_BOARD", "matrix").lower()
    if board_type == "touch_lcd":
        return TouchLCDBoard()
    else:
        return MatrixBoard()
