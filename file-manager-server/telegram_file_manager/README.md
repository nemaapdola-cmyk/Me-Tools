# Telegram File Manager Bot

A powerful and intuitive Telegram bot for remote file management with advanced features including terminal access, system monitoring, and archive support.

## Features

- 📁 **Directory Navigation**: Browse through your server's file system with intuitive inline keyboards
- 📤 **File Upload/Download**: Upload files directly to your server or download any file with one click
- ⚙️ **File Operations**: Create, delete, rename folders and files
- 💻 **Terminal Access**: Execute shell commands directly from Telegram
- 📊 **System Monitoring**: View CPU, memory, disk usage, and network statistics
- 📦 **Archive Support**: Compress folders to ZIP and extract ZIP/RAR archives
- 🛡️ **Security**: Configurable access control and file type restrictions
- 📱 **Responsive UI**: Clean, intuitive inline keyboard interface

## Installation

### Prerequisites

- Python 3.7+
- Telegram Bot Token (get one from [@BotFather](https://t.me/BotFather))

### Setup

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create your `.env` file by copying the example:
```bash
cp .env.example .env
```

4. Edit the `.env` file with your configuration:
```bash
TELEGRAM_BOT_TOKEN=your_bot_token_here
ADMIN_USER_ID=your_telegram_user_id  # Optional, for restricted access
DEFAULT_WORKING_DIR=/path/to/monitor  # Defaults to current directory
```

5. Run the bot:
```bash
python main.py
```

## Configuration

| Environment Variable | Description | Default |
|---------------------|-------------|---------|
| `TELEGRAM_BOT_TOKEN` | Your Telegram bot token | Required |
| `ADMIN_USER_ID` | Restrict access to specific user ID | None (all users allowed) |
| `DEFAULT_WORKING_DIR` | Root directory for file operations | Current directory |
| `MAX_FILE_SIZE` | Maximum file size in bytes | 20971520 (20MB) |
| `ALLOWED_FILE_TYPES` | Comma-separated allowed file extensions, or 'all' | all |
| `FILES_PER_PAGE` | Number of files/folders per page | 10 |
| `COMPRESSION_LEVEL` | ZIP compression level (1-9) | 6 |

## Usage

### Commands

- `/start` - Show the main menu with file management options
- `/help` - Display help information
- `/stats` - Show bot statistics and system information

### File Management

1. Use the **Main Menu** buttons to navigate to different sections
2. Browse directories using the folder icons
3. Use pagination buttons (if directory has many items) to navigate through pages
4. Select files to view details and perform operations

### Terminal Access

1. Click **"💻 Terminal"** from the main menu
2. Use the quick command buttons or send custom commands directly
3. Results will be displayed with status and output

### Archive Operations

1. Select a file or folder
2. Choose the **"📦 Compress"** option
3. Select the desired archive format (ZIP currently supported)
4. For extraction, select an archive file and choose **"📥 Download"** to extract it

## Security Features

- **Path Validation**: Prevents directory traversal attacks
- **File Type Filtering**: Blocks potentially dangerous file types (.exe, .bat, etc.)
- **Size Limits**: Configurable maximum file upload size
- **Access Control**: Optional admin-only mode
- **Command Timeout**: Terminal commands timeout after 30 seconds

## Architecture

The bot follows a modular design with:

- `config.py` - Centralized configuration management
- `bot/file_manager_bot.py` - Main bot application class
- `handlers/file_handler.py` - File operation handlers
- `handlers/system_handler.py` - System and terminal handlers
- `utils/file_operations.py` - Core file operation utilities
- `utils/keyboard.py` - Inline keyboard generation

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Disclaimer

⚠️ **Use at your own risk**: This bot provides direct access to your file system and terminal. Only grant access to trusted users, and be careful when executing commands. The developer is not responsible for any data loss or security issues that may arise from using this tool.
