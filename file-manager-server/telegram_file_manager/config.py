import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the Telegram File Manager Bot"""

    # Telegram Bot Configuration
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")

    # Admin user ID (optional, if None, all users have access)
    ADMIN_USER_ID = os.getenv('ADMIN_USER_ID', None)
    if ADMIN_USER_ID:
        ADMIN_USER_ID = int(ADMIN_USER_ID)

    # Default working directory
    DEFAULT_WORKING_DIR = os.getenv('DEFAULT_WORKING_DIR', os.getcwd())

    # Security settings
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 20 * 1024 * 1024))  # 20MB default
    ALLOWED_FILE_TYPES = os.getenv('ALLOWED_FILE_TYPES', 'all').split(',')

    # Pagination settings
    FILES_PER_PAGE = int(os.getenv('FILES_PER_PAGE', 10))

    # Compression settings
    COMPRESSION_LEVEL = int(os.getenv('COMPRESSION_LEVEL', 6))

    # Command prefixes
    COMMAND_PREFIXES = ['/', '!', '.']

    # Allowed file extensions for security
    BLOCKED_EXTENSIONS = ['.exe', '.bat', '.sh', '.bin', '.scr']

    # Maximum recursion depth for file operations
    MAX_RECURSION_DEPTH = int(os.getenv('MAX_RECURSION_DEPTH', 100))

    # Session timeout in minutes
    SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', 60))

    @staticmethod
    def is_allowed_file(filename: str) -> bool:
        """Check if file extension is allowed"""
        import os
        _, ext = os.path.splitext(filename.lower())
        if ext in Config.BLOCKED_EXTENSIONS:
            return False
        if 'all' in Config.ALLOWED_FILE_TYPES or Config.ALLOWED_FILE_TYPES[0] == '':
            return True
        return ext.lstrip('.') in Config.ALLOWED_FILE_TYPES

    @staticmethod
    def validate_path(path: str) -> bool:
        """Validate if path is safe (no directory traversal)"""
        import os
        # Normalize the path
        normalized_path = os.path.normpath(path)

        # Check if path contains parent directory references
        if '..' in normalized_path.split(os.sep):
            return False

        # Check if path is within allowed directory
        abs_path = os.path.abspath(normalized_path)
        allowed_base = os.path.abspath(Config.DEFAULT_WORKING_DIR)

        return abs_path.startswith(allowed_base)
