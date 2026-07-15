#!/usr/bin/env python
"""Independent console entry point for the dummy data generator.

Usage:
    python run.py --samples 10 --orders 10 --data-dir data
"""
from dummy_data_generator.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
