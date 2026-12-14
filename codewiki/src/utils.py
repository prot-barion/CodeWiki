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

    CP1251_EXTENSIONS = {
        ".c", ".cpp", ".h", ".hpp",
        ".rc", ".idl", ".asm", ".inc"
    }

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
        """Load text using BOM detection first, then extension-based encoding."""

        # Проверяем сигнатуру BOM
        with open(filepath, "rb") as f:
            bom = f.read(4)

        # BOM всегда имеет приоритет над расширением.
        # UTF-32 проверяется раньше UTF-16, поскольку
        # BOM UTF-32 LE начинается с BOM UTF-16 LE.
        if bom.startswith(codecs.BOM_UTF32_LE) or \
           bom.startswith(codecs.BOM_UTF32_BE):
            encoding = "utf-32"

        elif bom.startswith(codecs.BOM_UTF8):
            encoding = "utf-8-sig"

        elif bom.startswith(codecs.BOM_UTF16_LE) or \
             bom.startswith(codecs.BOM_UTF16_BE):
            encoding = "utf-16"

        else:
            # BOM отсутствует — определяем кодировку по расширению
            extension = Path(filepath).suffix.lower()

            if extension == ".muidb":
                # UTF-16 LE по умолчанию, если BOM отсутствует
                encoding = "utf-16-le"

            elif extension in FileManager.CP1251_EXTENSIONS:
                encoding = "cp1251"

            else:
                encoding = "utf-8"

        with open(filepath, "r", encoding=encoding) as f:
            return f.read()


file_manager = FileManager()
