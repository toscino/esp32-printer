"""
src/main.py
Application Entrypoint for ESP32 Morning Dump Network Printer.
"""

from src.core.app import App

def main():
    app = App()
    app.setup()
    
    # Run immediate initial print on boot if configured, or enter trigger loop
    app.execute_print_job()
    app.run_loop()

if __name__ == "__main__":
    main()
