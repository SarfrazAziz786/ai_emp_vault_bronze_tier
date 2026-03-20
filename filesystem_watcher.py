#!/usr/bin/env python3
"""
Filesystem Watcher for Obsidian Vault
Monitors Inbox/ folder for new files and creates actionable tasks in Needs_Action/
Part of the Personal AI Employee - Bronze Tier
"""

import os
import time
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import shutil
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('Logs/filesystem_watcher.log', mode='a')
    ]
)
logger = logging.getLogger(__name__)

VAULT_PATH = Path(__file__).parent
INBOX_PATH = VAULT_PATH / "Inbox"
NEEDS_ACTION_PATH = VAULT_PATH / "Needs_Action"
LOGS_PATH = VAULT_PATH / "Logs"

class InboxWatcherHandler(FileSystemEventHandler):
    """
    Watches Inbox folder for new files and creates actionable task files
    """

    def __init__(self):
        self.processed_files = set()
        LOGS_PATH.mkdir(exist_ok=True)

    def on_created(self, event):
        """Handle new file creation in Inbox"""
        if event.is_directory:
            return

        source_path = Path(event.src_path)

        # Skip hidden files and system files
        if source_path.name.startswith('.'):
            return

        # Give file time to be fully written
        time.sleep(0.5)

        try:
            # Create metadata file in Needs_Action
            self._create_action_file(source_path)
        except Exception as e:
            logger.error(f"Error processing file {source_path.name}: {e}")

    def _create_action_file(self, source_path):
        """Create an action file with metadata in Needs_Action folder"""

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_size = source_path.stat().st_size

        # Create filename: FILE_[original]_[timestamp].md
        file_stem = source_path.stem
        action_filename = f"FILE_{file_stem}_{timestamp}.md"
        action_filepath = NEEDS_ACTION_PATH / action_filename

        # Create metadata file
        content = f"""---
type: file_drop
original_name: {source_path.name}
source: Inbox/
size: {file_size} bytes
created: {datetime.now().isoformat()}
status: pending
---

# File Drop: {source_path.name}

New file detected in Inbox folder.

## File Details
- **Name:** {source_path.name}
- **Size:** {file_size} bytes
- **Type:** {source_path.suffix}
- **Dropped:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Next Steps
1. Review file content
2. Determine required action
3. Create plan in Plans/ folder
4. Move this file to Done/ when complete

*Created by: filesystem_watcher.py*
"""

        action_filepath.write_text(content)
        logger.info(f"✓ Created action file: {action_filename}")
        logger.info(f"  Source: {source_path.name}")
        logger.info(f"  Size: {file_size} bytes")


def start_watcher():
    """Start the filesystem watcher"""

    NEEDS_ACTION_PATH.mkdir(exist_ok=True)
    LOGS_PATH.mkdir(exist_ok=True)

    logger.info("=" * 60)
    logger.info("Filesystem Watcher Started")
    logger.info("=" * 60)
    logger.info(f"Monitoring: {INBOX_PATH}")
    logger.info(f"Action folder: {NEEDS_ACTION_PATH}")
    logger.info(f"Logs: {LOGS_PATH}")
    logger.info("=" * 60)

    event_handler = InboxWatcherHandler()
    observer = Observer()
    observer.schedule(event_handler, str(INBOX_PATH), recursive=False)

    try:
        observer.start()
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Filesystem Watcher stopped by user")
        observer.stop()
    except Exception as e:
        logger.error(f"Watcher error: {e}")
        observer.stop()

    observer.join()


if __name__ == "__main__":
    start_watcher()
