#!/usr/bin/env python3
"""Start the Hybrid EA Flask server"""

import os
import sys
import logging

# Change to script directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

try:
    logger.info("Starting Hybrid EA Backend Server...")
    logger.info("Python: " + sys.version)
    
    # Import and run the Flask app
    from server import app, CONFIG
    
    logger.info("Flask app loaded successfully")
    logger.info(f"Debug mode: {CONFIG['debug_mode']}")
    logger.info(f"Ollama model: {CONFIG['ollama_model']}")
    logger.info(f"Server listening on {CONFIG['server_host']}:{CONFIG['server_port']}")
    
    # Start the Flask server
    app.run(
        host=CONFIG['server_host'],
        port=CONFIG['server_port'],
        debug=CONFIG['debug_mode'],
        use_reloader=False
    )
    
except Exception as e:
    logger.error(f"Failed to start server: {e}", exc_info=True)
    sys.exit(1)
