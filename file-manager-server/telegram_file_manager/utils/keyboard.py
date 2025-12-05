from telebot import types
from typing import List, Dict, Optional
import os
from config import Config


class KeyboardManager:
    """Utility class for creating inline keyboards for the file manager bot"""

    @staticmethod
    def get_main_keyboard(current_path: str = Config.DEFAULT_WORKING_DIR) -> types.InlineKeyboardMarkup:
        """
        Create main keyboard with file management options

        Args:
            current_path: Current directory path

        Returns:
            InlineKeyboardMarkup with main options
        """
        keyboard = types.InlineKeyboardMarkup(row_width=2)

        # Navigation buttons
        up_btn = types.InlineKeyboardButton("📁 Up Directory", callback_data=f"nav_up:{current_path}")
        refresh_btn = types.InlineKeyboardButton("🔄 Refresh", callback_data=f"refresh:{current_path}")

        # File operations buttons
        new_folder_btn = types.InlineKeyboardButton("🆕 New Folder", callback_data=f"new_folder:{current_path}")
        upload_btn = types.InlineKeyboardButton("📤 Upload File", callback_data=f"upload:{current_path}")

        # System operations
        terminal_btn = types.InlineKeyboardButton("💻 Terminal", callback_data=f"terminal:{current_path}")
        system_info_btn = types.InlineKeyboardButton("📊 System Info", callback_data="sys_info")

        keyboard.add(up_btn, refresh_btn)
        keyboard.add(new_folder_btn, upload_btn)
        keyboard.add(terminal_btn)
        keyboard.add(system_info_btn)

        return keyboard

    @staticmethod
    def get_directory_keyboard(
        path: str,
        items: List[Dict],
        page: int = 0,
        items_per_page: int = Config.FILES_PER_PAGE
    ) -> types.InlineKeyboardMarkup:
        """
        Create keyboard with directory contents

        Args:
            path: Current directory path
            items: List of directory items
            page: Current page number
            items_per_page: Number of items per page

        Returns:
            InlineKeyboardMarkup with directory contents
        """
        keyboard = types.InlineKeyboardMarkup(row_width=1)

        # Calculate pagination
        start_idx = page * items_per_page
        end_idx = start_idx + items_per_page
        page_items = items[start_idx:end_idx]

        # Add items to keyboard
        for item in page_items:
            if item['is_dir']:
                # Folder button
                folder_btn = types.InlineKeyboardButton(
                    f"📁 {item['name']}",
                    callback_data=f"open_dir:{item['path']}"
                )
                keyboard.add(folder_btn)
            else:
                # File buttons
                file_emoji = KeyboardManager._get_file_emoji(item['type'])

                # Main file action button
                file_btn = types.InlineKeyboardButton(
                    f"{file_emoji} {item['name']} ({KeyboardManager._get_human_readable_size(item['size'])})",
                    callback_data=f"file_info:{item['path']}"
                )
                keyboard.add(file_btn)

        # Add pagination if needed
        total_pages = (len(items) + items_per_page - 1) // items_per_page

        if total_pages > 1:
            nav_row = []

            if page > 0:
                prev_btn = types.InlineKeyboardButton(
                    "⬅️ Previous",
                    callback_data=f"page:{path}:{page-1}"
                )
                nav_row.append(prev_btn)

            nav_row.append(types.InlineKeyboardButton(
                f"📄 {page + 1}/{total_pages}",
                callback_data="noop"
            ))

            if page < total_pages - 1:
                next_btn = types.InlineKeyboardButton(
                    "Next ➡️",
                    callback_data=f"page:{path}:{page+1}"
                )
                nav_row.append(next_btn)

            keyboard.add(*nav_row)

        # Add navigation buttons
        nav_buttons = []

        # Up directory button if not root
        if path != Config.DEFAULT_WORKING_DIR and os.path.dirname(path) != path:
            up_btn = types.InlineKeyboardButton(
                "📁 Up",
                callback_data=f"nav_up:{path}"
            )
            nav_buttons.append(up_btn)

        # Refresh button
        refresh_btn = types.InlineKeyboardButton(
            "🔄 Refresh",
            callback_data=f"refresh:{path}"
        )
        nav_buttons.append(refresh_btn)

        # Main menu button
        menu_btn = types.InlineKeyboardButton(
            "🏠 Menu",
            callback_data="main_menu"
        )
        nav_buttons.append(menu_btn)

        keyboard.add(*nav_buttons)

        return keyboard

    @staticmethod
    def get_file_actions_keyboard(file_path: str) -> types.InlineKeyboardMarkup:
        """
        Create keyboard with file action options

        Args:
            file_path: Path to the file

        Returns:
            InlineKeyboardMarkup with file actions
        """
        keyboard = types.InlineKeyboardMarkup(row_width=2)

        filename = os.path.basename(file_path)
        file_emoji = KeyboardManager._get_file_emoji(
            os.path.splitext(filename)[1].lower().lstrip('.')
        )

        # Download button
        download_btn = types.InlineKeyboardButton(
            f"📥 Download {file_emoji}",
            callback_data=f"download:{file_path}"
        )

        # Delete button
        delete_btn = types.InlineKeyboardButton(
            "🗑️ Delete",
            callback_data=f"delete_confirm:{file_path}"
        )

        # Rename button
        rename_btn = types.InlineKeyboardButton(
            "✏️ Rename",
            callback_data=f"rename:{file_path}"
        )

        # File info button
        info_btn = types.InlineKeyboardButton(
            "ℹ️ Info",
            callback_data=f"file_info:{file_path}"
        )

        # Back button
        back_btn = types.InlineKeyboardButton(
            "🔙 Back",
            callback_data=f"back_to_dir:{os.path.dirname(file_path)}"
        )

        keyboard.add(download_btn, delete_btn)
        keyboard.add(rename_btn, info_btn)
        keyboard.add(back_btn)

        return keyboard

    @staticmethod
    def get_delete_confirmation_keyboard(item_path: str) -> types.InlineKeyboardMarkup:
        """
        Create confirmation keyboard for delete operation

        Args:
            item_path: Path to the item to delete

        Returns:
            InlineKeyboardMarkup with confirmation options
        """
        keyboard = types.InlineKeyboardMarkup(row_width=2)

        confirm_btn = types.InlineKeyboardButton(
            "✅ Confirm Delete",
            callback_data=f"delete:{item_path}"
        )

        cancel_btn = types.InlineKeyboardButton(
            "❌ Cancel",
            callback_data=f"cancel_delete:{item_path}"
        )

        keyboard.add(confirm_btn, cancel_btn)

        return keyboard

    @staticmethod
    def get_terminal_keyboard(current_path: str) -> types.InlineKeyboardMarkup:
        """
        Create keyboard for terminal operations

        Args:
            current_path: Current working directory

        Returns:
            InlineKeyboardMarkup with terminal options
        """
        keyboard = types.InlineKeyboardMarkup(row_width=2)

        # Common commands
        pwd_btn = types.InlineKeyboardButton(" pwd ", callback_data=f"cmd:{current_path}:pwd")
        ls_btn = types.InlineKeyboardButton(" ls ", callback_data=f"cmd:{current_path}:ls -la")
        df_btn = types.InlineKeyboardButton(" df ", callback_data=f"cmd:{current_path}:df -h")

        # System info
        ps_btn = types.InlineKeyboardButton(" ps ", callback_data=f"cmd:{current_path}:ps aux --no-headers | head -10")
        free_btn = types.InlineKeyboardButton("free", callback_data=f"cmd:{current_path}:free -h")

        # Navigation
        back_btn = types.InlineKeyboardButton("🔙 Back", callback_data=f"back_to_dir:{current_path}")
        menu_btn = types.InlineKeyboardButton("🏠 Menu", callback_data="main_menu")

        keyboard.add(pwd_btn, ls_btn, df_btn)
        keyboard.add(ps_btn, free_btn)
        keyboard.add(back_btn, menu_btn)

        return keyboard

    @staticmethod
    def get_system_info_keyboard() -> types.InlineKeyboardMarkup:
        """
        Create keyboard for system information

        Returns:
            InlineKeyboardMarkup with system info options
        """
        keyboard = types.InlineKeyboardMarkup(row_width=2)

        # System info buttons
        cpu_btn = types.InlineKeyboardButton("📊 CPU", callback_data="sys_cpu")
        memory_btn = types.InlineKeyboardButton("💾 Memory", callback_data="sys_memory")
        disk_btn = types.InlineKeyboardButton("💿 Disk", callback_data="sys_disk")
        network_btn = types.InlineKeyboardButton("🌐 Network", callback_data="sys_network")

        # Back button
        back_btn = types.InlineKeyboardButton("🔙 Back", callback_data="main_menu")

        keyboard.add(cpu_btn, memory_btn, disk_btn, network_btn)
        keyboard.add(back_btn)

        return keyboard

    @staticmethod
    def _get_file_emoji(file_type: str) -> str:
        """
        Get appropriate emoji for file type

        Args:
            file_type: Type of file

        Returns:
            Emoji string
        """
        emoji_map = {
            'folder': '📁',
            'image': '🖼️',
            'video': '🎬',
            'audio': '🎵',
            'document': '📄',
            'archive': '📦',
            'code': '💻',
            'text': '📝',
            'executable': '⚙️',
            'default': '📄'
        }

        # Handle file extensions
        ext_map = {
            '.py': '🐍',
            '.js': '📜',
            '.html': '🌐',
            '.css': '🎨',
            '.json': '📋',
            '.xml': '📋',
            '.pdf': '📑',
            '.doc': '📄',
            '.docx': '📄',
            '.txt': '📝',
            '.jpg': '🖼️',
            '.jpeg': '🖼️',
            '.png': '🖼️',
            '.gif': '🖼️',
            '.mp4': '🎬',
            '.avi': '🎬',
            '.mp3': '🎵',
            '.zip': '📦',
            '.rar': '📦',
            '.7z': '📦',
        }

        # First check specific extensions
        if file_type in ext_map:
            return ext_map[file_type]

        # Then check general types
        if file_type in emoji_map:
            return emoji_map[file_type]

        return emoji_map['default']

    @staticmethod
    def _get_human_readable_size(size_bytes: int) -> str:
        """
        Convert bytes to human readable format

        Args:
            size_bytes: Size in bytes

        Returns:
            Human readable size string
        """
        if size_bytes == 0:
            return "0 B"

        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1

        return f"{size_bytes:.2f} {size_names[i]}"

    @staticmethod
    def get_compression_keyboard(file_path: str) -> types.InlineKeyboardMarkup:
        """
        Create keyboard for compression options

        Args:
            file_path: Path to the file/directory to compress

        Returns:
            InlineKeyboardMarkup with compression options
        """
        keyboard = types.InlineKeyboardMarkup(row_width=2)

        # Compression format options
        zip_btn = types.InlineKeyboardButton(
            "📦 ZIP",
            callback_data=f"compress_zip:{file_path}"
        )
        rar_btn = types.InlineKeyboardButton(
            "📦 RAR",
            callback_data=f"compress_rar:{file_path}"
        )

        # Back button
        back_btn = types.InlineKeyboardButton(
            "🔙 Back",
            callback_data=f"file_info:{file_path}"
        )

        keyboard.add(zip_btn, rar_btn)
        keyboard.add(back_btn)

        return keyboard
