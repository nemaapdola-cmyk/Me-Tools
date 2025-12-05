#!/usr/bin/env python3
"""
Telegram File Manager Bot - Main Entry Point
"""

import os
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from bot.file_manager_bot import TelegramFileManagerBot
from config import Config


def main():
    """Main entry point for the Telegram File Manager Bot"""

    print("🚀 Starting Telegram File Manager Bot...")
    print(f"📁 Monitoring directory: {Config.DEFAULT_WORKING_DIR}")

    if Config.ADMIN_USER_ID:
        print(f"👤 Admin user ID: {Config.ADMIN_USER_ID}")
    else:
        print("👤 Admin access: Disabled (all users have access)")

    print(f"🔧 Max file size: {Config.MAX_FILE_SIZE / (1024 * 1024):.1f} MB")
    print(f"📋 Files per page: {Config.FILES_PER_PAGE}")

    try:
        # Create and run the bot
        bot = TelegramFileManagerBot()
        bot.run(polling=True, threaded=False)

    except KeyboardInterrupt:
        print("\n🛑 Bot interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"💥 Error running bot: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
