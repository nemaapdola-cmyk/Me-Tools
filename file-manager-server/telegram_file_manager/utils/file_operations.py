import os
import shutil
import zipfile
import rarfile
import subprocess
import tempfile
import mimetypes
from typing import List, Dict, Optional, Tuple
from pathlib import Path
from config import Config


class FileOperations:
    """Utility class for handling file operations in the file manager"""

    @staticmethod
    def get_directory_contents(path: str) -> List[Dict]:
        """
        Get contents of a directory with detailed information

        Args:
            path: Directory path to list contents

        Returns:
            List of dictionaries containing file/folder information
        """
        contents = []

        if not os.path.exists(path) or not os.path.isdir(path):
            return contents

        # Get all items in directory
        items = os.listdir(path)

        # Separate directories and files
        dirs = []
        files = []

        for item in items:
            item_path = os.path.join(path, item)
            stat = os.stat(item_path)

            item_info = {
                'name': item,
                'path': item_path,
                'size': stat.st_size,
                'modified': stat.st_mtime,
                'is_dir': os.path.isdir(item_path),
                'type': 'folder' if os.path.isdir(item_path) else FileOperations._get_file_type(item)
            }

            if os.path.isdir(item_path):
                dirs.append(item_info)
            else:
                files.append(item_info)

        # Sort directories and files separately
        dirs.sort(key=lambda x: x['name'].lower())
        files.sort(key=lambda x: x['name'].lower())

        return dirs + files

    @staticmethod
    def _get_file_type(filename: str) -> str:
        """
        Determine file type based on extension

        Args:
            filename: Name of the file

        Returns:
            String describing file type
        """
        _, ext = os.path.splitext(filename.lower())

        if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']:
            return 'image'
        elif ext in ['.mp4', '.avi', '.mkv', '.mov', '.wmv']:
            return 'video'
        elif ext in ['.mp3', '.wav', '.flac', '.aac']:
            return 'audio'
        elif ext in ['.pdf', '.doc', '.docx', '.txt', '.rtf']:
            return 'document'
        elif ext in ['.zip', '.rar', '.7z', '.tar', '.gz']:
            return 'archive'
        else:
            return 'file'

    @staticmethod
    def create_directory(path: str, dir_name: str) -> bool:
        """
        Create a new directory

        Args:
            path: Parent directory path
            dir_name: Name of the new directory

        Returns:
            Boolean indicating success
        """
        try:
            new_path = os.path.join(path, dir_name)
            os.makedirs(new_path, exist_ok=True)
            return True
        except Exception as e:
            print(f"Error creating directory {new_path}: {str(e)}")
            return False

    @staticmethod
    def delete_file_or_directory(path: str) -> bool:
        """
        Delete a file or directory recursively

        Args:
            path: Path to delete

        Returns:
            Boolean indicating success
        """
        try:
            if os.path.isfile(path):
                os.remove(path)
            elif os.path.isdir(path):
                shutil.rmtree(path)
            return True
        except Exception as e:
            print(f"Error deleting {path}: {str(e)}")
            return False

    @staticmethod
    def rename_file_or_directory(old_path: str, new_name: str) -> bool:
        """
        Rename a file or directory

        Args:
            old_path: Current path
            new_name: New name (without full path)

        Returns:
            Boolean indicating success
        """
        try:
            dir_path = os.path.dirname(old_path)
            new_path = os.path.join(dir_path, new_name)
            os.rename(old_path, new_path)
            return True
        except Exception as e:
            print(f"Error renaming {old_path} to {new_path}: {str(e)}")
            return False

    @staticmethod
    def execute_command(command: str, cwd: str = None) -> Tuple[str, str, int]:
        """
        Execute a shell command safely

        Args:
            command: Command to execute
            cwd: Working directory (optional)

        Returns:
            Tuple of (stdout, stderr, return_code)
        """
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd or os.getcwd(),
                capture_output=True,
                text=True,
                timeout=30  # 30 second timeout
            )
            return result.stdout, result.stderr, result.returncode
        except subprocess.TimeoutExpired:
            return "", "Command timed out after 30 seconds", 1
        except Exception as e:
            return "", f"Error executing command: {str(e)}", 1

    @staticmethod
    def compress_directory(source_dir: str, archive_path: str, format: str = 'zip') -> bool:
        """
        Compress a directory to zip or other formats

        Args:
            source_dir: Directory to compress
            archive_path: Output archive path
            format: Archive format ('zip' or 'rar')

        Returns:
            Boolean indicating success
        """
        try:
            if format.lower() == 'zip':
                with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=Config.COMPRESSION_LEVEL) as zipf:
                    for root, dirs, files in os.walk(source_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, source_dir)
                            zipf.write(file_path, arcname)
                return True
            else:
                # For RAR, we'd need additional tools - for now just return False
                return False
        except Exception as e:
            print(f"Error compressing directory {source_dir}: {str(e)}")
            return False

    @staticmethod
    def extract_archive(archive_path: str, extract_to: str) -> bool:
        """
        Extract zip or rar archive

        Args:
            archive_path: Path to archive
            extract_to: Directory to extract to

        Returns:
            Boolean indicating success
        """
        try:
            if archive_path.lower().endswith('.zip'):
                with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_to)
                return True
            elif archive_path.lower().endswith('.rar'):
                with rarfile.RarFile(archive_path) as rar_ref:
                    rar_ref.extractall(extract_to)
                return True
            else:
                return False
        except Exception as e:
            print(f"Error extracting archive {archive_path}: {str(e)}")
            return False

    @staticmethod
    def upload_file_to_path(file_content: bytes, filename: str, target_path: str) -> bool:
        """
        Upload file content to a specific path

        Args:
            file_content: Raw file content
            filename: Name of the file to save
            target_path: Target directory path

        Returns:
            Boolean indicating success
        """
        try:
            full_path = os.path.join(target_path, filename)

            # Validate file type
            if not Config.is_allowed_file(filename):
                return False

            with open(full_path, 'wb') as f:
                f.write(file_content)
            return True
        except Exception as e:
            print(f"Error uploading file {filename}: {str(e)}")
            return False

    @staticmethod
    def get_file_size_mb(filepath: str) -> float:
        """
        Get file size in MB

        Args:
            filepath: Path to the file

        Returns:
            Size in MB as float
        """
        try:
            size_bytes = os.path.getsize(filepath)
            size_mb = size_bytes / (1024 * 1024)
            return round(size_mb, 2)
        except:
            return 0.0

    @staticmethod
    def get_human_readable_size(size_bytes: int) -> str:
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
