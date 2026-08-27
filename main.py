"""
main.py
Root entrypoint for ESP32 Morning Dump Network Printer.
Delegates execution to src.core.app.
"""

import sys

# Ensure current directory and /remote mount are in sys.path
for p in ('/remote', '.', ''):
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from src.core.app import App
    app = App()
    app.setup()
    app.execute_print_job()
    app.run_loop()
except Exception as e:
    import sys
    print(f"\n[FATAL ERROR] Failed to run App: {e}")
    sys.print_exception(e)
