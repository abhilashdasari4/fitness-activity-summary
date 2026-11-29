"""
main.py
-------
Main entry point for Fitness Activity Summary (DataSpark Challenge Project #34).
Launches the Tkinter GUI by default, or the terminal CLI when passed `--cli`.
"""

import os
import sys

# Ensure the project folder is on sys.path
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)


def main():
    if "--cli" in sys.argv:
        from cli import run_cli
        run_cli()
        return

    try:
        import tkinter  # noqa: F401
    except ImportError:
        print("Error: Tkinter is not installed in this Python environment.")
        print("On Windows, reinstall Python with the 'tcl/tk and IDLE' option checked.")
        print("On Ubuntu/Debian Linux, run: sudo apt-get install python3-tk")
        print("\nYou can still run the terminal version using: python cli.py")
        sys.exit(1)

    try:
        import matplotlib  # noqa: F401
    except ImportError:
        print("Error: Matplotlib is not installed.")
        print("Please run: pip install -r requirements.txt")
        print("Or run the terminal interface without charts: python cli.py")
        sys.exit(1)

    from modules.gui import launch_gui
    launch_gui()


if __name__ == "__main__":
    main()
