"""
Storage Disk Scanner & Analyzer Module for Jarvis AI (jague-AI)
Ultra-fast disk storage breakdown scanner and temp junk cleaner.
"""

import os
import shutil
import tempfile


def get_quick_dir_size_gb(dir_path):
    """Calculates top-level size of a directory in GB quickly"""
    total = 0
    if not os.path.exists(dir_path):
        return 0.0
    try:
        with os.scandir(dir_path) as entry_iter:
            for entry in entry_iter:
                try:
                    if entry.is_file(follow_symlinks=False):
                        total += entry.stat().st_size
                    elif entry.is_dir(follow_symlinks=False):
                        with os.scandir(entry.path) as sub_iter:
                            for sub in sub_iter:
                                if sub.is_file(follow_symlinks=False):
                                    total += sub.stat().st_size
                except Exception:
                    pass
    except Exception:
        pass
    return round(total / (1024 ** 3), 2)


def get_storage_breakdown(drive_letter="C:\\"):
    """
    Returns drive usage breakdown dictionary:
    - total_gb, free_gb, used_gb, percent_used
    - categories: Videos, Pictures, Documents, Downloads, Desktop, Apps & System
    """
    total, used, free = shutil.disk_usage(drive_letter)

    total_gb = round(total / (1024 ** 3), 1)
    used_gb = round(used / (1024 ** 3), 1)
    free_gb = round(free / (1024 ** 3), 1)
    percent_used = int((used / total) * 100)

    user_home = os.path.expanduser("~")

    videos_gb = get_quick_dir_size_gb(os.path.join(user_home, "Videos"))
    pictures_gb = get_quick_dir_size_gb(os.path.join(user_home, "Pictures"))
    docs_gb = get_quick_dir_size_gb(os.path.join(user_home, "Documents"))
    downloads_gb = get_quick_dir_size_gb(os.path.join(user_home, "Downloads"))
    desktop_gb = get_quick_dir_size_gb(os.path.join(user_home, "Desktop"))

    user_data_total = videos_gb + pictures_gb + docs_gb + downloads_gb + desktop_gb
    system_apps_gb = max(0.0, round(used_gb - user_data_total, 1))

    return {
        "drive": drive_letter,
        "total_gb": total_gb,
        "used_gb": used_gb,
        "free_gb": free_gb,
        "percent_used": percent_used,
        "categories": {
            "🎬 Videos": videos_gb,
            "🖼️ Pictures": pictures_gb,
            "📥 Downloads": downloads_gb,
            "📄 Documents": docs_gb,
            "🖥️ Desktop": desktop_gb,
            "⚙️ Apps & System": system_apps_gb
        }
    }


def clean_temp_junk():
    """Cleans temporary Windows cache files and returns freed size in MB"""
    temp_dir = tempfile.gettempdir()
    freed_bytes = 0

    if os.path.exists(temp_dir):
        try:
            with os.scandir(temp_dir) as entry_iter:
                for entry in entry_iter:
                    try:
                        if entry.is_file(follow_symlinks=False):
                            sz = entry.stat().st_size
                            os.remove(entry.path)
                            freed_bytes += sz
                    except Exception:
                        pass
        except Exception:
            pass

    freed_mb = round(freed_bytes / (1024 ** 2), 1)
    return freed_mb


if __name__ == "__main__":
    res = get_storage_breakdown()
    print("Drive C Free GB:", res["free_gb"], "Total GB:", res["total_gb"], "Used %:", res["percent_used"])
