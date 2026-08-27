"""
experiments/snippets/color_flash_test.py
Color Channel Order Verification Test

Cycles through:
1. BLUE   x 1 flash
2. RED    x 2 flashes
3. GREEN  x 3 flashes
4. YELLOW x 4 flashes
5. WHITE  x 5 flashes

Run via mpremote:
    mpremote mount . run experiments/snippets/color_flash_test.py
"""

import time
from matrix import LEDMatrix, RED, GREEN, BLUE, YELLOW, WHITE, OFF
import config

matrix = LEDMatrix(pin=config.PIN_MATRIX_LED, brightness=config.DEFAULT_BRIGHTNESS)

def show_color_flashes(name, color, count):
    print(f"--- Flashing {name} ({count} time{'s' if count > 1 else ''}) ---")
    for i in range(count):
        print(f"  [{name}] Flash {i+1} of {count}")
        matrix.fill(color)
        matrix.show()
        time.sleep(0.35)
        
        matrix.clear()
        matrix.show()
        time.sleep(0.25)

    time.sleep(0.6)


def main():
    print("==================================================")
    print("     RGB / Color Channel Order Verification      ")
    print("==================================================")
    print("Watch the LEDs and compare with the terminal log:")
    print("  1. BLUE   x 1")
    print("  2. RED    x 2")
    print("  3. GREEN  x 3")
    print("  4. YELLOW x 4")
    print("  5. WHITE  x 5")
    print("Press Ctrl+C to stop.")
    print("==================================================")

    iteration = 1
    while True:
        print(f"\n>>> SEQUENCE LOOP #{iteration} <<<")
        
        # 1. Blue: 1 flash
        show_color_flashes("BLUE", BLUE, 1)

        # 2. Red: 2 flashes
        show_color_flashes("RED", RED, 2)

        # 3. Green: 3 flashes
        show_color_flashes("GREEN", GREEN, 3)

        # 4. Yellow: 4 flashes
        show_color_flashes("YELLOW", YELLOW, 4)

        # 5. White: 5 flashes
        show_color_flashes("WHITE", WHITE, 5)

        time.sleep(1.0)
        iteration += 1


if __name__ == "__main__":
    main()
