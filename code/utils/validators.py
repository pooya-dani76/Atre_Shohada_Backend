
from pathlib import Path
from PIL import Image, UnidentifiedImageError


ALLOWED_FILES = {
    "image": {
        "extensions": {".jpg", ".jpeg", ".png", ".webp", ".gif"},
        "mime_types": {
            "image/jpeg",
            "image/png",
            "image/webp",
            "image/gif",
        },
    },
    "video": {
        "extensions": {".mp4", ".webm", ".mov", ".mkv"},
        "mime_types": {
            "video/mp4",
            "video/webm",
            "video/quicktime",
            "video/x-matroska",
            "application/octet-stream",
        },
    },
    "audio": {
        "extensions": {".mp3", ".wav", ".ogg", ".m4a", ".aac"},
        "mime_types": {
            "audio/mpeg",
            "audio/wav",
            "audio/x-wav",
            "audio/ogg",
            "audio/mp4",
            "audio/m4a",
            "audio/x-m4a",
            "audio/aac",
            "video/mp4",
            "application/octet-stream",
        },
    },
}


def validate_gallery_file(file, media_type):
    if media_type not in ALLOWED_FILES:
        raise ValueError("نوع رسانه معتبر نیست.")

    config = ALLOWED_FILES[media_type]

    extension = Path(file.name).suffix.lower()

    if extension not in config["extensions"]:
        raise ValueError("پسوند فایل با نوع رسانه سازگار نیست.")

    content_type = getattr(file, "content_type", None)

    if (
        content_type
        and content_type.lower() not in config["mime_types"]
    ):
        raise ValueError("فرمت اعلام‌شده فایل معتبر نیست.")

    if media_type == "image":
        try:
            file.seek(0)

            with Image.open(file) as image:
                image.verify()

        except (UnidentifiedImageError, OSError, ValueError):
            raise ValueError("فایل ارسال‌شده یک تصویر معتبر نیست.")

        finally:
            file.seek(0)

    else:
        file.seek(0)
        header = file.read(32)
        file.seek(0)

        if not header:
            raise ValueError("فایل خالی است.")

        if media_type == "video":
            valid = (
                header.startswith(b"\x1A\x45\xDF\xA3")
                or (
                    len(header) >= 8
                    and header[4:8] == b"ftyp"
                )
            )

            if not valid:
                raise ValueError("ساختار فایل ویدیویی معتبر نیست.")

        elif media_type == "audio":
            valid = (
                header.startswith(b"ID3")
                or header.startswith(b"\xFF\xFB")
                or header.startswith(b"\xFF\xF3")
                or header.startswith(b"\xFF\xF2")
                or header.startswith(b"RIFF")
                or header.startswith(b"OggS")
                or header.startswith(b"fLaC")
                or header.startswith(b"ADIF")
                or header.startswith(b"\xFF\xF1")
                or header.startswith(b"\xFF\xF9")
            )

            # M4A / MP4 audio container
            if len(header) >= 12 and header[4:8] == b"ftyp":
                brand = header[8:12]

                valid_m4a_brands = {
                    b"M4A ",
                    b"M4B ",
                    b"M4P ",
                    b"isom",
                    b"iso2",
                    b"mp41",
                    b"mp42",
                    b"MSNV",
                }

                if brand in valid_m4a_brands:
                    valid = True

            if not valid:
                raise ValueError("ساختار فایل صوتی معتبر نیست.")
