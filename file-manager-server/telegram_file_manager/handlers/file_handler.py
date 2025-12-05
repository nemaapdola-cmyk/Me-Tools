import os
import time
from typing import Any, Dict

import telebot
from config import Config
from telebot.types import CallbackQuery, Message
from utils.file_operations import FileOperations
from utils.keyboard import KeyboardManager


class FileHandler:
    """Handler class for file management operations in the bot"""

    def __init__(self, bot_instance):
        self.bot = bot_instance
        self.user_states: Dict[int, Dict[str, Any]] = {}
        self.upload_requests: Dict[int, str] = {}

    def setup_handlers(self):
        """Setup all file-related handlers"""
        self._setup_callback_handlers()
        self._setup_message_handlers()

    def _setup_callback_handlers(self):
        """Setup callback query handlers"""

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("open_dir:")
        )
        def handle_open_directory(call: CallbackQuery):
            self._handle_open_directory(call)

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("nav_up:")
        )
        def handle_navigate_up(call: CallbackQuery):
            self._handle_navigate_up(call)

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("refresh:")
        )
        def handle_refresh(call: CallbackQuery):
            self._handle_refresh(call)

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("new_folder:")
        )
        def handle_new_folder_request(call: CallbackQuery):
            self._handle_new_folder_request(call)

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("upload:")
        )
        def handle_upload_request(call: CallbackQuery):
            self._handle_upload_request(call)

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("file_info:")
        )
        def handle_file_info(call: CallbackQuery):
            self._handle_file_info(call)

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("download:")
        )
        def handle_download(call: CallbackQuery):
            self._handle_download(call)

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("delete_confirm:")
        )
        def handle_delete_confirmation_request(call: CallbackQuery):
            self._handle_delete_confirmation_request(call)

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("delete:")
        )
        def handle_delete(call: CallbackQuery):
            self._handle_delete(call)

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("rename:")
        )
        def handle_rename_request(call: CallbackQuery):
            self._handle_rename_request(call)

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("page:")
        )
        def handle_pagination(call: CallbackQuery):
            self._handle_pagination(call)

        @self.bot.callback_query_handler(func=lambda call: call.data == "main_menu")
        def handle_main_menu(call: CallbackQuery):
            self._handle_main_menu(call)

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("back_to_dir:")
        )
        def handle_back_to_directory(call: CallbackQuery):
            self._handle_back_to_directory(call)

        @self.bot.callback_query_handler(
            func=lambda call: call.data.startswith("compress_")
        )
        def handle_compress_request(call: CallbackQuery):
            self._handle_compress_request(call)

    def _setup_message_handlers(self):
        """Setup message handlers for text input and file uploads"""

        @self.bot.message_handler(
            func=lambda message: message.chat.id in self.upload_requests
        )
        def handle_file_upload(message: Message):
            self._handle_file_upload(message)

        @self.bot.message_handler(
            func=lambda message: self._is_user_renaming(message.chat.id)
        )
        def handle_rename_input(message: Message):
            self._handle_rename_input(message)

        @self.bot.message_handler(
            func=lambda message: self._is_user_creating_folder(message.chat.id)
        )
        def handle_create_folder_input(message: Message):
            self._handle_create_folder_input(message)

    def _check_access(self, user_id: int) -> bool:
        """Check if user has access to the bot"""
        if Config.ADMIN_USER_ID is None:
            return True
        return user_id == Config.ADMIN_USER_ID

    def _handle_open_directory(self, call: CallbackQuery):
        """Handle opening a directory"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            path = call.data.split(":", 1)[1]
            if not Config.validate_path(path):
                self.bot.answer_callback_query(call.id, "Invalid path")
                return

            contents = FileOperations.get_directory_contents(path)
            keyboard = KeyboardManager.get_directory_keyboard(path, contents)

            self.bot.edit_message_text(
                f"📂 <b>Directory:</b> {path}\n"
                f"📁 <b>Folders:</b> {[item['name'] for item in contents if item['is_dir']]}\n"
                f"📄 <b>Files:</b> {len([item for item in contents if not item['is_dir']])}",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error opening directory: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_navigate_up(self, call: CallbackQuery):
        """Handle navigating up to parent directory"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            current_path = call.data.split(":", 1)[1]
            parent_path = os.path.dirname(current_path)

            if parent_path == current_path:
                # Already at root
                self.bot.answer_callback_query(call.id, "Already at root directory")
                return

            contents = FileOperations.get_directory_contents(parent_path)
            keyboard = KeyboardManager.get_directory_keyboard(parent_path, contents)

            self.bot.edit_message_text(
                f"📂 <b>Directory:</b> {parent_path}\n"
                f"📁 <b>Folders:</b> {[item['name'] for item in contents if item['is_dir']]}\n"
                f"📄 <b>Files:</b> {len([item for item in contents if not item['is_dir']])}",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error navigating up: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_refresh(self, call: CallbackQuery):
        """Handle refreshing directory contents"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            path = call.data.split(":", 1)[1]
            contents = FileOperations.get_directory_contents(path)
            keyboard = KeyboardManager.get_directory_keyboard(path, contents)

            self.bot.edit_message_text(
                f"🔄 <b>Refreshed Directory:</b> {path}\n"
                f"📁 <b>Folders:</b> {[item['name'] for item in contents if item['is_dir']]}\n"
                f"📄 <b>Files:</b> {len([item for item in contents if not item['is_dir']])}",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error refreshing: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_new_folder_request(self, call: CallbackQuery):
        """Handle request to create new folder"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            path = call.data.split(":", 1)[1]
            self.user_states[call.from_user.id] = {
                "action": "create_folder",
                "target_path": path,
                "timestamp": time.time(),
            }

            self.bot.edit_message_text(
                f"🆕 Enter name for new folder in:\n<code>{path}</code>",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error requesting new folder: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_upload_request(self, call: CallbackQuery):
        """Handle request to upload file"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            path = call.data.split(":", 1)[1]
            self.upload_requests[call.from_user.id] = path

            self.bot.edit_message_text(
                f"📤 Upload file to:\n<code>{path}</code>\n\nSend the file now...",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error requesting upload: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_file_info(self, call: CallbackQuery):
        """Handle viewing file information"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            file_path = call.data.split(":", 1)[1]

            if os.path.isfile(file_path):
                file_size = FileOperations.get_file_size_mb(file_path)
                file_ext = os.path.splitext(file_path)[1]

                keyboard = KeyboardManager.get_file_actions_keyboard(file_path)

                self.bot.edit_message_text(
                    f"📄 <b>File Info:</b>\n"
                    f"<b>Name:</b> {os.path.basename(file_path)}\n"
                    f"<b>Path:</b> {file_path}\n"
                    f"<b>Size:</b> {file_size} MB\n"
                    f"<b>Type:</b> {file_ext or 'Unknown'}\n"
                    f"<b>Last Modified:</b> {time.ctime(os.path.getmtime(file_path))}",
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=keyboard,
                    parse_mode="HTML",
                )
            else:
                # It's a directory
                contents = FileOperations.get_directory_contents(file_path)
                num_files = len([item for item in contents if not item["is_dir"]])
                num_dirs = len([item for item in contents if item["is_dir"]])

                total_size = sum(
                    os.path.getsize(item["path"])
                    for item in contents
                    if not item["is_dir"]
                )
                total_size_mb = (
                    round(total_size / (1024 * 1024), 2) if total_size > 0 else 0
                )

                keyboard = KeyboardManager.get_directory_keyboard(file_path, contents)

                self.bot.edit_message_text(
                    f"📁 <b>Directory Info:</b>\n"
                    f"<b>Name:</b> {os.path.basename(file_path)}\n"
                    f"<b>Path:</b> {file_path}\n"
                    f"<b>Contents:</b> {num_dirs} folders, {num_files} files\n"
                    f"<b>Total Size:</b> {total_size_mb} MB\n"
                    f"<b>Modified:</b> {time.ctime(os.path.getmtime(file_path))}",
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=keyboard,
                    parse_mode="HTML",
                )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error getting file info: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_download(self, call: CallbackQuery):
        """Handle downloading a file"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            file_path = call.data.split(":", 1)[1]

            if not os.path.exists(file_path) or os.path.isdir(file_path):
                self.bot.answer_callback_query(call.id, "File not found")
                return

            if os.path.getsize(file_path) > Config.MAX_FILE_SIZE:
                self.bot.answer_callback_query(
                    call.id,
                    f"File too large to download ({FileOperations.get_file_size_mb(file_path)} MB)",
                )
                return

            with open(file_path, "rb") as file:
                self.bot.send_document(
                    call.message.chat.id,
                    file,
                    caption=f"Downloaded: {os.path.basename(file_path)}",
                )

            self.bot.answer_callback_query(call.id, "File downloaded successfully!")

        except Exception as e:
            self.bot.answer_callback_query(call.id, f"Error downloading file: {str(e)}")

    def _handle_delete_confirmation_request(self, call: CallbackQuery):
        """Handle request for delete confirmation"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            item_path = call.data.split(":", 1)[1]
            item_name = os.path.basename(item_path)

            keyboard = KeyboardManager.get_delete_confirmation_keyboard(item_path)

            self.bot.edit_message_text(
                f"🗑️ <b>Confirm Deletion</b>\n\n"
                f"Are you sure you want to delete:\n"
                f"<code>{item_name}</code>\n\n"
                f"<b>This action cannot be undone!</b>",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error preparing deletion: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_delete(self, call: CallbackQuery):
        """Handle actual deletion of file/directory"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            item_path = call.data.split(":", 1)[1]
            item_name = os.path.basename(item_path)

            success = FileOperations.delete_file_or_directory(item_path)

            if success:
                self.bot.edit_message_text(
                    f"✅ Successfully deleted: <code>{item_name}</code>",
                    call.message.chat.id,
                    call.message.message_id,
                    parse_mode="HTML",
                )
            else:
                self.bot.edit_message_text(
                    f"❌ Failed to delete: <code>{item_name}</code>",
                    call.message.chat.id,
                    call.message.message_id,
                    parse_mode="HTML",
                )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error during deletion: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_rename_request(self, call: CallbackQuery):
        """Handle request to rename file/directory"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            item_path = call.data.split(":", 1)[1]
            current_name = os.path.basename(item_path)

            self.user_states[call.from_user.id] = {
                "action": "rename",
                "target_path": item_path,
                "timestamp": time.time(),
            }

            self.bot.edit_message_text(
                f"✏️ Enter new name for:\n<code>{current_name}</code>",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error requesting rename: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_pagination(self, call: CallbackQuery):
        """Handle pagination of directory contents"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            parts = call.data.split(":")
            path = parts[1]
            page = int(parts[2])

            contents = FileOperations.get_directory_contents(path)
            keyboard = KeyboardManager.get_directory_keyboard(path, contents, page)

            self.bot.edit_message_text(
                f"📂 <b>Directory:</b> {path}\n"
                f"📁 <b>Folders:</b> {[item['name'] for item in contents if item['is_dir']]}\n"
                f"📄 <b>Files:</b> {len([item for item in contents if not item['is_dir']])}",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error during pagination: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_main_menu(self, call: CallbackQuery):
        """Handle returning to main menu"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            keyboard = KeyboardManager.get_main_keyboard()

            self.bot.edit_message_text(
                "🤖 <b>Telegram File Manager</b>\n\n"
                "Choose an option to manage your files:",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error loading main menu: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_back_to_directory(self, call: CallbackQuery):
        """Handle going back to a directory"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            path = call.data.split(":", 1)[1]
            contents = FileOperations.get_directory_contents(path)
            keyboard = KeyboardManager.get_directory_keyboard(path, contents)

            self.bot.edit_message_text(
                f"📂 <b>Directory:</b> {path}\n"
                f"📁 <b>Folders:</b> {[item['name'] for item in contents if item['is_dir']]}\n"
                f"📄 <b>Files:</b> {len([item for item in contents if not item['is_dir']])}",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error going back: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_compress_request(self, call: CallbackQuery):
        """Handle compression requests"""
        if not self._check_access(call.from_user.id):
            self.bot.answer_callback_query(call.id, "Access denied")
            return

        try:
            parts = call.data.split(":", 1)
            compress_type = parts[0].split("_")[1]  # compress_zip or compress_rar
            item_path = parts[1]

            item_name = os.path.basename(item_path)
            archive_name = f"{item_name}.{compress_type}"
            archive_path = os.path.join(os.path.dirname(item_path), archive_name)

            if compress_type == "zip":
                success = FileOperations.compress_directory(
                    item_path, archive_path, "zip"
                )
            else:
                # For now, only support zip
                success = False

            if success:
                self.bot.edit_message_text(
                    f"📦 Successfully compressed <code>{item_name}</code> to <code>{archive_name}</code>",
                    call.message.chat.id,
                    call.message.message_id,
                    parse_mode="HTML",
                )
            else:
                self.bot.edit_message_text(
                    f"❌ Failed to compress <code>{item_name}</code>",
                    call.message.chat.id,
                    call.message.message_id,
                    parse_mode="HTML",
                )
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Error during compression: {str(e)}",
                call.message.chat.id,
                call.message.message_id,
            )

    def _handle_file_upload(self, message: Message):
        """Handle receiving uploaded files"""
        if not self._check_access(message.from_user.id):
            self.bot.reply_to(message, "Access denied")
            return

        if message.from_user.id not in self.upload_requests:
            return

        target_path = self.upload_requests[message.from_user.id]

        try:
            if message.document:
                file_info = self.bot.get_file(message.document.file_id)
                downloaded_file = self.bot.download_file(file_info.file_path)

                if not Config.is_allowed_file(message.document.file_name):
                    self.bot.reply_to(message, "❌ File type not allowed")
                    return

                success = FileOperations.upload_file_to_path(
                    downloaded_file, message.document.file_name, target_path
                )

                if success:
                    self.bot.reply_to(
                        message,
                        f"✅ File '{message.document.file_name}' uploaded successfully!",
                    )
                else:
                    self.bot.reply_to(
                        message,
                        f"❌ Failed to upload file '{message.document.file_name}'",
                    )
            else:
                self.bot.reply_to(message, "Please send a document file")
        except Exception as e:
            self.bot.reply_to(message, f"❌ Error uploading file: {str(e)}")
        finally:
            # Remove the upload request
            del self.upload_requests[message.from_user.id]

    def _handle_rename_input(self, message: Message):
        """Handle rename input from user"""
        if not self._check_access(message.from_user.id):
            self.bot.reply_to(message, "Access denied")
            return

        if not self._is_user_renaming(message.from_user.id):
            return

        try:
            old_path = self.user_states[message.from_user.id]["target_path"]
            new_name = message.text.strip()

            # Validate the new name
            if not new_name or "/" in new_name or "\\" in new_name:
                self.bot.reply_to(message, "❌ Invalid name. Cannot contain / or \\")
                return

            success = FileOperations.rename_file_or_directory(old_path, new_name)

            if success:
                new_path = os.path.join(os.path.dirname(old_path), new_name)
                self.bot.reply_to(
                    message, f"✅ Renamed successfully to <code>{new_name}</code>"
                )

                # Show info for the renamed item
                if os.path.isfile(new_path):
                    self._show_file_info_after_action(message.chat.id, new_path)
                else:
                    # Go back to directory view
                    contents = FileOperations.get_directory_contents(
                        os.path.dirname(new_path)
                    )
                    keyboard = KeyboardManager.get_directory_keyboard(
                        os.path.dirname(new_path), contents
                    )

                    self.bot.send_message(
                        message.chat.id,
                        f"📂 <b>Directory:</b> {os.path.dirname(new_path)}\n"
                        f"📁 <b>Folders:</b> {[item['name'] for item in contents if item['is_dir']]}\n"
                        f"📄 <b>Files:</b> {len([item for item in contents if not item['is_dir']])}",
                        reply_markup=keyboard,
                        parse_mode="HTML",
                    )
            else:
                self.bot.reply_to(
                    message,
                    f"❌ Failed to rename <code>{os.path.basename(old_path)}</code>",
                )
        except Exception as e:
            self.bot.reply_to(message, f"❌ Error during rename: {str(e)}")
        finally:
            # Clean up user state
            if message.from_user.id in self.user_states:
                del self.user_states[message.from_user.id]

    def _handle_create_folder_input(self, message: Message):
        """Handle folder creation input from user"""
        if not self._check_access(message.from_user.id):
            self.bot.reply_to(message, "Access denied")
            return

        if not self._is_user_creating_folder(message.from_user.id):
            return

        try:
            target_path = self.user_states[message.from_user.id]["target_path"]
            folder_name = message.text.strip()

            # Validate folder name
            if not folder_name or "/" in folder_name or "\\" in folder_name:
                self.bot.reply_to(
                    message, "❌ Invalid folder name. Cannot contain / or \\"
                )
                return

            success = FileOperations.create_directory(target_path, folder_name)

            if success:
                self.bot.reply_to(
                    message, f"✅ Folder '{folder_name}' created successfully!"
                )

                # Show updated directory contents
                new_path = os.path.join(target_path, folder_name)
                contents = FileOperations.get_directory_contents(target_path)
                keyboard = KeyboardManager.get_directory_keyboard(target_path, contents)

                self.bot.send_message(
                    message.chat.id,
                    f"📂 <b>Directory:</b> {target_path}\n"
                    f"📁 <b>Folders:</b> {[item['name'] for item in contents if item['is_dir']]}\n"
                    f"📄 <b>Files:</b> {len([item for item in contents if not item['is_dir']])}",
                    reply_markup=keyboard,
                    parse_mode="HTML",
                )
            else:
                self.bot.reply_to(
                    message, f"❌ Failed to create folder '{folder_name}'"
                )
        except Exception as e:
            self.bot.reply_to(message, f"❌ Error creating folder: {str(e)}")
        finally:
            # Clean up user state
            if message.from_user.id in self.user_states:
                del self.user_states[message.from_user.id]

    def _show_file_info_after_action(self, chat_id: int, file_path: str):
        """Show file info after an action"""
        file_size = FileOperations.get_file_size_mb(file_path)
        file_ext = os.path.splitext(file_path)[1]

        keyboard = KeyboardManager.get_file_actions_keyboard(file_path)

        self.bot.send_message(
            chat_id,
            f"📄 <b>File Info:</b>\n"
            f"<b>Name:</b> {os.path.basename(file_path)}\n"
            f"<b>Path:</b> {file_path}\n"
            f"<b>Size:</b> {file_size} MB\n"
            f"<b>Type:</b> {file_ext or 'Unknown'}\n"
            f"<b>Last Modified:</b> {time.ctime(os.path.getmtime(file_path))}",
            reply_markup=keyboard,
            parse_mode="HTML",
        )

    def _is_user_renaming(self, user_id: int) -> bool:
        """Check if user is in rename state"""
        if user_id in self.user_states:
            return self.user_states[user_id].get("action") == "rename"
        return False

    def _is_user_creating_folder(self, user_id: int) -> bool:
        """Check if user is in create folder state"""
        if user_id in self.user_states:
            return self.user_states[user_id].get("action") == "create_folder"
        return False
