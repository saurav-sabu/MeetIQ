import logging
import os
from datetime import datetime

# Determine the project base directory by going up three levels from this file
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Directory where log files will be stored (e.g., <BASE_DIR>/data/logs)
LOG_DIR = os.path.join(BASE_DIR, "data", "logs")

# Ensure the log directory exists (no error if it already exists)
os.makedirs(LOG_DIR, exist_ok=True)

# Create a timestamped log filename to avoid collisions and to help with rotation/archival
LOG_FILE = f"{datetime.now().strftime('%Y_%m_%d_%H_%M_%S')}.log"

# Full path to the log file
LOG_PATH = os.path.join(LOG_DIR, LOG_FILE)

# Configure the root logging behavior:
# - filename: write logs to the file at LOG_PATH
# - format: include timestamp, level, logger name and message
# - level: capture INFO and above
logging.basicConfig(
    filename=LOG_PATH,
    format="[%(asctime)s] [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO
)

# Named logger for the application. Use this to emit log messages: logger.info(...), logger.error(...), etc.
logger = logging.getLogger("MeetIQ")
