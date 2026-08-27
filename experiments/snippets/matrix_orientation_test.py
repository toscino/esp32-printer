"""
experiments/snippets/matrix_orientation_test.py
Matrix Physical Edge & Smiley Orientation Test

Sequence:
1. Top Row (Y=0)    : Flash WHITE x 1
2. Right Col (X=7)  : Flash WHITE x 2
3. Bottom Row (Y=7) : Flash WHITE x 3
4. Left Col (X=0)   : Flash WHITE x 4
5. Smiley Face (Eyes on Top, Smile on Bottom) for 4 seconds

Run via mpremote:
    mpremote mount . run experiments/snippets/matrix_orientation_test.py
"""

import time
import config
from matrix import LEDMatrix, WHITE, YELLOW, OFF

matrix = LEDMatrix(pin=config.PIN_MATRIX_LED, brightness=config.DEFAULT_BRIGHTNESS)

def flash_edge(name, coord_type, index, count):
    print(f"--- [FLASH] {name} ({count} time{'s' if count > 1 else ''}) ---")
    for i in range(count):
        print(f"  {name}: flash {i+1} of {count}")
        matrix.clear()
        for pos in range(8):
            if coord_type == 'row':
                matrix.set_pixel(pos, index, WHITE)
            else:
                matrix.set_pixel(index, pos, WHITE)
        matrix.show()
        time.sleep(0.35)
        
        matrix.clear()
        matrix.show()
        time.sleep(0.25)
        
    time.sleep(0.5)

def draw_smiley(duration_sec=4.0):
    print("--- [DISPLAY] Smiley Face (Eyes on Top, Smile on Bottom) ---")
    matrix.clear()
    
    # Eyes (Row 2, Cols 2 and 5)
    matrix.set_pixel(2, 2, YELLOW)
    matrix.set_pixel(5, 2, YELLOW)

    # Smile (Rows 5-6)
    matrix.set_pixel(1, 5, YELLOW)
    matrix.set_pixel(2, 6, YELLOW)
    matrix.set_pixel(3, 6, YELLOW)
    matrix.set_pixel(4, 6, YELLOW)
    matrix.set_pixel(5, 6, YELLOW)
    matrix.set_pixel(6, 5, YELLOW)

    matrix.show()
    time.sleep(duration_sec)
    matrix.clear()
    matrix.show()
    time.sleep(0.8)

def main():
    print("==================================================")
    print("      Matrix Edge & Smiley Orientation Test       ")
    print("==================================================")
    print("Sequence:")
    print("  1. TOP ROW    (Y=0) : Flash WHITE x 1")
    print("  2. RIGHT COL  (X=7) : Flash WHITE x 2")
    print("  3. BOTTOM ROW (Y=7) : Flash WHITE x 3")
    print("  4. LEFT COL   (X=0) : Flash WHITE x 4")
    print("  5. SMILEY FACE      : Display for 4s")
    print("==================================================")

    loop_count = 1
    while True:
        print(f"\n>>> SEQUENCE LOOP #{loop_count} <<<")

        # 1. Top row (y=0): 1 flash
        flash_edge("TOP ROW (Y=0)", 'row', 0, 1)

        # 2. Right column (x=7): 2 flashes
        flash_edge("RIGHT COL (X=7)", 'col', 7, 2)

        # 3. Bottom row (y=7): 3 flashes
        flash_edge("BOTTOM ROW (Y=7)", 'row', 7, 3)

        # 4. Left column (x=0): 4 flashes
        flash_edge("LEFT COL (X=0)", 'col', 0, 4)

        # 5. Smiley face
        draw_smiley(duration_sec=4.0)

        loop_count += 1

if __name__ == "__main__":
    main()
