import os
import time
from typing import Any, Dict

import psutil
import telebot
from config import Config
from telebot.types import CallbackQuery, Message
from utils.file_operations import FileOperations
from utils.keyboard import KeyboardManager


class SystemHandler:
    """Handler class for system operations and terminal functionality"""

    def __init__(self, bot_instance):
        self.bot = bot_instance
        self.terminal_requests: Dict[int, str] = {}  # user_id -> current_path

    def setup_handlers(self):
        """Setup all system-related handlers"""
        self._setup_system_callback_handlers()

    def _setup_system_callback_handlers(self):
        """Setup system operation callback handlers"""

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("terminal:")
        )
        def handle_terminal_request(call: CallbackQuery):
            self._handle_terminal_request(call)

        @self.bot.callback_query_handler(func=lambda call: call.data.startswith("cmd:"))
        def handle_terminal_command(call: CallbackQuery):
            self._handle_terminal_command(call)

        @self.bot.callback_query_handler(func=lambda call: call.data == "sys_info")
        def handle_system_info_request(call: CallbackQuery):
            self._handle_system_info_request(call)

        @self.bot.callback_query_handler(func=lambda call: call.data == "sys_cpu")
        def handle_cpu_info(call: CallbackQuery):
            self._handle_cpu_info(call)

        @self.bot.callback_query_handler(func=lambda call: call.data == "sys_memory")
        def handle_memory_info(call: CallbackQuery):
            self._handle_memory_info(call)

        @self.bot.callback_query_handler(func=lambda call: call.data == "sys_disk")
        def handle_disk_info(call: CallbackQuery):
            self._handle_disk_info(call)

        @self.bot.callback_query_handler(func=lambda call: call.data == "sys_network")
        def handle_network_info(call: CallbackQuery):
            self._handle_network_info(call)

    def _check_access(self, user_id: int) -> bool:
        """Check if user has access to the bot"""
        if Config.ADMIN_USER_ID is None:
            return True
        return user_id == Config.ADMIN_USER_ID

    def _handle_terminal_request(self, call: CallbackQuery):
        """Handle request to open terminal"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            current_path = call.data.split(":", 1)[1]

            keyboard = KeyboardManager.get_terminal_keyboard(current_path)

            self.bot.edit_message_text(
                f"💻 <b>Terminal Access</b>\n\n"
                f"Current directory: <code>{current_path}</code>\n\n"
                f"<i>Choose a command or send a custom command:</i>",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error opening terminal: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_terminal_command(self, call: CallbackQuery):
        """Handle execution of a terminal command"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            parts = call.data.split(":", 2)
            current_path = parts[1]
            command = parts[2]

            stdout, stderr, return_code = FileOperations.execute_command(
                command, current_path
            )

            # Limit output length to avoid Telegram message limits
            output = stdout if stdout else stderr
            if len(output) > 3000:
                output = output[:3000] + "\n... (output truncated)"

            # Add command and status info
            status_emoji = "✅" if return_code == 0 else "❌"
            response = (
                f"💻 <b>Command:</b> <code>{command}</code>\n"
                f"📁 <b>Directory:</b> <code>{current_path}</code>\n"
                f"📊 <b>Status:</b> {status_emoji} {return_code}\n\n"
                f"📤 <b>Output:</b>\n<code>{output}</code>"
            )

            keyboard = KeyboardManager.get_terminal_keyboard(current_path)

            self.bot.edit_message_text(
                response,
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error executing command: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_system_info_request(self, call: CallbackQuery):
        """Handle request to view system information"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            keyboard = KeyboardManager.get_system_info_keyboard()

            # Get basic system info
            boot_time = psutil.boot_time()
            uptime = time.time() - boot_time

            response = (
                f"🖥️ <b>System Information</b>\n\n"
                f"📅 <b>Uptime:</b> {self._format_uptime(uptime)}\n"
                f"🔌 <b>Boot Time:</b> {time.ctime(boot_time)}\n\n"
                f"<i>Select a category for detailed information:</i>"
            )

            self.bot.edit_message_text(
                response,
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error getting system info: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_cpu_info(self, call: CallbackQuery):
        """Handle request to view CPU information"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            # Get CPU info
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count_logical = psutil.cpu_count(logical=True)
            cpu_count_physical = psutil.cpu_count(logical=False)
            cpu_freq = psutil.cpu_freq()

            frequency = f"{cpu_freq.current:.2f} MHz" if cpu_freq else "Unknown"

            keyboard = KeyboardManager.get_system_info_keyboard()

            response = (
                f"📊 <b>CPU Information</b>\n\n"
                f"📈 <b>Usage:</b> {cpu_percent}%\n"
                f"⚡ <b>Physical Cores:</b> {cpu_count_physical}\n"
                f"⚡ <b>Logical Cores:</b> {cpu_count_logical}\n"
                f"㎐ <b>Frequency:</b> {frequency}"
            )

            self.bot.edit_message_text(
                response,
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error getting CPU info: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_memory_info(self, call: CallbackQuery):
        """Handle request to view memory information"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            # Get memory info
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()

            keyboard = KeyboardManager.get_system_info_keyboard()

            response = (
                f"💾 <b>Memory Information</b>\n\n"
                f"📋 <b>Total Memory:</b> {self._bytes_to_gb(memory.total)} GB\n"
                f"📥 <b>Available Memory:</b> {self._bytes_to_gb(memory.available)} GB\n"
                f"📈 <b>Used Memory:</b> {self._bytes_to_gb(memory.used)} GB ({memory.percent}%)\n"
                f"📉 <b>Free Memory:</b> {self._bytes_to_gb(memory.free)} GB\n\n"
                f"🔄 <b>Swap Total:</b> {self._bytes_to_gb(swap.total)} GB\n"
                f"🔄 <b>Swap Used:</b> {self._bytes_to_gb(swap.used)} GB ({swap.percent}%)"
            )

            self.bot.edit_message_text(
                response,
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error getting memory info: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_disk_info(self, call: CallbackQuery):
        """Handle request to view disk information"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            # Get disk info
            disk_usage = psutil.disk_usage("/")

            keyboard = KeyboardManager.get_system_info_keyboard()

            response = (
                f"💿 <b>Disk Information</b>\n\n"
                f"💾 <b>Total Space:</b> {self._bytes_to_gb(disk_usage.total)} GB\n"
                f"📥 <b>Used Space:</b> {self._bytes_to_gb(disk_usage.used)} GB\n"
                f"📉 <b>Free Space:</b> {self._bytes_to_gb(disk_usage.free)} GB\n"
                f"📈 <b>Usage:</b> {disk_usage.percent}%"
            )

            self.bot.edit_message_text(
                response,
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error getting disk info: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_network_info(self, call: CallbackQuery):
        """Handle request to view network information"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            # Get network info
            net_io = psutil.net_io_counters()

            keyboard = KeyboardManager.get_system_info_keyboard()

            response = (
                f"🌐 <b>Network Information</b>\n\n"
                f"📥 <b>Bytes Sent:</b> {self._bytes_to_mb(net_io.bytes_sent)} MB\n"
                f"📤 <b>Bytes Received:</b> {self._bytes_to_mb(net_io.bytes_recv)} MB\n"
                f"📨 <b>Packets Sent:</b> {net_io.packets_sent:,}\n"
                f"📨 <b>Packets Received:</b> {net_io.packets_recv:,}"
            )

            self.bot.edit_message_text(
                response,
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error getting network info: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _format_uptime(self, uptime_seconds: float) -> str:
        """Format uptime in seconds to a human-readable format"""
        days = int(uptime_seconds // 86400)
        hours = int((uptime_seconds % 86400) // 3600)
        minutes = int((uptime_seconds % 3600) // 60)
        seconds = int(uptime_seconds % 60)

        parts = []
        if days > 0:
            parts.append(f"{days}d")
        if hours > 0:
            parts.append(f"{hours}h")
        if minutes > 0:
            parts.append(f"{minutes}m")
        if seconds > 0 or not parts:
            parts.append(f"{seconds}s")

        return " ".join(parts)

    def _bytes_to_gb(self, bytes_value: int) -> str:
        """Convert bytes to GB with 2 decimal places"""
        gb_value = bytes_value / (1024**3)
        return f"{gb_value:.2f}"

    def _bytes_to_mb(self, bytes_value: int) -> str:
        """Convert bytes to MB with 2 decimal places"""
        mb_value = bytes_value / (1024**2)
        return f"{mb_value:.2f}"

    def handle_custom_command(self, message: Message):
        """Handle custom terminal command sent by user"""
        if not self._check_access(message.from_user.id):
            self.bot.reply_to(message, "Access denied")
            return

        command = message.text.strip()

        if not command:
            self.bot.reply_to(message, "Please enter a command to execute")
            return

        # Check if user is in terminal mode
        current_path = self.terminal_requests.get(message.from_user.id, os.getcwd())

        try:
            stdout, stderr, return_code = FileOperations.execute_command(
                command, current_path
            )

            # Limit output length to avoid Telegram message limits
            output = stdout if stdout else stderr
            if len(output) > 3000:
                output = output[:3000] + "\n... (output truncated)"

            # Add command and status info
            status_emoji = "✅" if return_code == 0 else "❌"
            response = (
                f"💻 <b>Command:</b> <code>{command}</code>\n"
                f"📁 <b>Directory:</b> <code>{current_path}</code>\n"
                f"📊 <b>Status:</b> {status_emoji} {return_code}\n\n"
                f"📤 <b>Output:</b>\n<code>{output}</code>"
            )

            keyboard = KeyboardManager.get_terminal_keyboard(current_path)

            self.bot.send_message(
                message.chat.id,
                response,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.reply_to(message, f"❌ Error executing command: {str(e)}")
