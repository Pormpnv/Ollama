#!/usr/bin/env python3
"""Test script to validate all modules load correctly"""

import sys
import os

print("Testing module imports...")

try:
    print("1. Loading config...", end=" ")
    import config
    print("OK")
    
    print("2. Loading data_fetcher...", end=" ")
    from data_fetcher import NewsAnalyzer, OptionsAnalyzer
    print("OK")
    
    print("3. Loading ollama_integration...", end=" ")
    from ollama_integration import OllamaAnalyzer
    print("OK")
    
    print("4. Loading signal_processor...", end=" ")
    from signal_processor import SignalProcessor
    print("OK")
    
    print("5. Loading server...", end=" ")
    import server
    print("OK")
    
    print("\nAll modules loaded successfully!")
    print("\nStarting Flask server...")
    print("-" * 50)
    
    # Start the Flask app
    app = server.app
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=False
    )
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
