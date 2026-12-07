import os
import json
from typing import Any, Optional, Dict
from pathlib import Path
import codecs

# ------------------------------------------------------------
# ---------------------- File Manager ---------------------
# ------------------------------------------------------------


class FileManager:
    """Handles file I/O operations."""

    CP1251_EXTENSIONS = {".c", ".cpp", ".h", ".hpp", ".rc", ".idl", ".asm", ".inc", ".muidb"}

    @staticmethod
    def ensure_directory(path: str) -> None:
        """Create directory if it doesn't exist."""
        os.makedirs(path, exist_ok=True)

    @staticmethod
    def save_json(data: Any, filepath: str) -> None:
        """Save data as JSON to file."""
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    @staticmethod
    def load_json(filepath: str) -> Optional[Dict[str, Any]]:
        """Load JSON from file, return None if file doesn't exist."""
        if not os.path.exists(filepath):
            return None

        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def save_text(content: str, filepath: str) -> None:
        """Save text content to file."""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

    @staticmethod
    def load_text(filepath: str) -> str:
        """Load text content from file, using UTF-8-SIG for BOM or CP1251 for specific extensions."""
        with open(filepath, "rb") as f:
            has_bom = f.read(3) == codecs.BOM_UTF8

        if has_bom:
            encoding = "utf-8-sig"
        elif Path(filepath).suffix.lower() in FileManager.CP1251_EXTENSIONS:
            encoding = "cp1251"
        else:
            encoding = "utf-8"

        with open(filepath, "r", encoding=encoding) as f:
            return f.read()


file_manager = FileManager()
