import os
import sys
import threading
import time
from datetime import datetime
from typing import Optional

import telebot
from config import Config
from handlers.file_handler import FileHandler
from handlers.system_handler import SystemHandler
from telebot.types import CallbackQuery, Message
from utils.keyboard import KeyboardManager


class TelegramFileManagerBot:
    """Main class for the Telegram File Manager Bot"""

    def __init__(self, token: Optional[str] = None):
        """
        Initialize the Telegram File Manager Bot

        Args:
            token: Telegram bot token (if not provided, will use from config)
        """
        bot_token = token or Config.TELEGRAM_BOT_TOKEN
        self.bot = telebot.TeleBot(bot_token)

        # Initialize handlers
        self.file_handler = FileHandler(self.bot)
        self.system_handler = SystemHandler(self.bot)

        # Setup handlers
        self.file_handler.setup_handlers()
        self.system_handler.setup_handlers()

        # Register main command handlers
        self._setup_command_handlers()

        # Track bot start time
        self.start_time = datetime.now()

    def _setup_command_handlers(self):
        """Setup command handlers for the bot"""

        @self.bot.message_handler(commands=["start"])
        def handle_start(message: Message):
            self._handle_start_command(message)

        @self.bot.message_handler(commands=["help"])
        def handle_help(message: Message):
            self._handle_help_command(message)

        @self.bot.message_handler(commands=["stats"])
        def handle_stats(message: Message):
            self._handle_stats_command(message)

        @self.bot.message_handler(content_types=["text"])
        def handle_text_messages(message: Message):
            self._handle_text_message(message)

    def _check_access(self, user_id: int) -> bool:
        """Check if user has access to the bot"""
        if Config.ADMIN_USER_ID is None:
            return True
        return user_id == Config.ADMIN_USER_ID

    def _handle_start_command(self, message: Message):
        """Handle /start command"""
        if not self._check_access(message.from_user.id):
            self.bot.reply_to(message, "❌ Access denied")
            return

        try:
            keyboard = KeyboardManager.get_main_keyboard()

            welcome_msg = (
                "🤖 <b>Telegram File Manager Bot</b>\n\n"
                "📁 <b>Features:</b>\n"
                "• Navigate through directories\n"
                "• Upload/download files\n"
                "• Create/delete/rename folders and files\n"
                "• Execute terminal commands\n"
                "• View system information\n"
                "• Support for ZIP/RAR archives\n\n"
                "<i>Use the buttons below to get started!</i>"
            )

            self.bot.reply_to(
                message, welcome_msg, reply_markup=keyboard, parse_mode="HTML"
            )
        except Exception as e:
            self.bot.reply_to(message, f"❌ Error: {str(e)}")

    def _handle_help_command(self, message: Message):
        """Handle /help command"""
        if not self._check_access(message.from_user.id):
            self.bot.reply_to(message, "❌ Access denied")
            return

        help_text = (
            "📚 <b>Telegram File Manager Help</b>\n\n"
            "<b>Navigation:</b>\n"
            "• Use 📁 Up Directory to go to parent folder\n"
            "• Click on folders to enter them\n"
            "• Use pagination buttons for large directories\n\n"
            "<b>File Operations:</b>\n"
            "• 📤 Upload files directly to current directory\n"
            "• 📥 Download any file with one click\n"
            "• ✏️ Rename files/folders\n"
            "• 🗑️ Delete files/folders with confirmation\n"
            "• 🆕 Create new folders\n\n"
            "<b>System Tools:</b>\n"
            "• 💻 Access terminal to execute commands\n"
            "• 📊 View system information (CPU, Memory, Disk)\n\n"
            "<b>Archive Support:</b>\n"
            "• Compress folders to ZIP format\n"
            "• Extract ZIP and RAR archives\n\n"
            "<i>Start with /start command for the main menu!</i>"
        )

        self.bot.reply_to(message, help_text, parse_mode="HTML")

    def _handle_stats_command(self, message: Message):
        """Handle /stats command"""
        if not self._check_access(message.from_user.id):
            self.bot.reply_to(message, "❌ Access denied")
            return

        try:
            # Calculate uptime
            uptime = datetime.now() - self.start_time

            # Get basic stats
            active_users = len(
                set([message.from_user.id])
            )  # Would be more comprehensive with persistent storage
            total_commands = getattr(self, "_command_count", 0)

            # Get directory stats
            try:
                total_files = 0
                total_dirs = 0
                for root, dirs, files in os.walk(Config.DEFAULT_WORKING_DIR):
                    total_files += len(files)
                    total_dirs += len(dirs)
                    if total_files + total_dirs > 10000:  # Prevent excessive processing
                        break

                total_size = 0
                for root, dirs, files in os.walk(Config.DEFAULT_WORKING_DIR):
                    for f in files:
                        fp = os.path.join(root, f)
                        try:
                            total_size += os.path.getsize(fp)
                        except OSError:
                            pass
                    if total_size > 10 * 1024 * 1024 * 1024:  # 10GB limit
                        break

                size_mb = round(total_size / (1024 * 1024), 2)
            except:
                total_files = "N/A"
                total_dirs = "N/A"
                size_mb = "N/A"

            stats_text = (
                "📊 <b>Bot Statistics</b>\n\n"
                f"⏱️ <b>Uptime:</b> {str(uptime).split('.')[0]}\n"
                f"📅 <b>Started:</b> {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"👥 <b>Active Users:</b> {active_users}\n"
                f"📥 <b>Commands Processed:</b> {total_commands}\n\n"
                f"📂 <b>Managed Directory:</b> {Config.DEFAULT_WORKING_DIR}\n"
                f"📁 <b>Total Folders:</b> {total_dirs}\n"
                f"📄 <b>Total Files:</b> {total_files}\n"
                f"💾 <b>Total Size:</b> {size_mb} MB"
            )

            self.bot.reply_to(message, stats_text, parse_mode="HTML")
        except Exception as e:
            self.bot.reply_to(message, f"❌ Error getting stats: {str(e)}")

    def _handle_text_message(self, message: Message):
        """Handle general text messages"""
        if not self._check_access(message.from_user.id):
            self.bot.reply_to(message, "❌ Access denied")
            return

        # Check if this is a custom command in terminal mode
        # For now, let's implement basic command handling
        text = message.text.strip().lower()

        if text.startswith("cd ") or text in ["ls", "dir", "pwd", "whoami", "uname -a"]:
            # Treat as terminal command
            self.system_handler.handle_custom_command(message)
        else:
            # For non-terminal commands, show main menu
            try:
                keyboard = KeyboardManager.get_main_keyboard()
                self.bot.reply_to(
                    message,
                    "🤖 <b>Telegram File Manager</b>\n\n"
                    "Choose an option to manage your files:",
                    reply_markup=keyboard,
                    parse_mode="HTML",
                )
            except Exception as e:
                self.bot.reply_to(message, f"❌ Error: {str(e)}")

    def run(self, polling: bool = True, threaded: bool = False):
        """
        Run the bot

        Args:
            polling: Whether to use long polling
            threaded: Whether to run in a separate thread
        """
        if threaded:
            # Run in a separate thread
            thread = threading.Thread(
                target=self.bot.polling, kwargs={"none_stop": True}
            )
            thread.daemon = True
            thread.start()
            print("Bot running in background thread...")
            return thread
        else:
            # Run in main thread
            print(f"Bot started at {datetime.now()}")
            print(f"Monitoring directory: {Config.DEFAULT_WORKING_DIR}")
            if Config.ADMIN_USER_ID:
                print(f"Admin user ID: {Config.ADMIN_USER_ID}")

            try:
                self.bot.infinity_polling(timeout=10, long_polling_timeout=5)
            except KeyboardInterrupt:
                print("\nShutting down bot...")
                sys.exit(0)
            except Exception as e:
                print(f"Error running bot: {e}")
                sys.exit(1)

    def stop(self):
        """Stop the bot gracefully"""
        try:
            self.bot.stop_polling()
            print("Bot stopped gracefully.")
        except Exception as e:
            print(f"Error stopping bot: {e}")
