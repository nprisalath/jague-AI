import os
import json
import winreg

apps = {}


# -------------------------
# Add Application
# -------------------------
def add_app(name, app_type, value):

    if not name:
        return

    name = name.lower().strip()

    if name not in apps:

        apps[name] = {
            "type": app_type,
            "value": value
        }


# ---------------------------------------------------
# Scan Start Menu Shortcuts
# ---------------------------------------------------
start_folders = [

    os.path.join(
        os.environ["PROGRAMDATA"],
        r"Microsoft\Windows\Start Menu\Programs"
    ),

    os.path.join(
        os.environ["APPDATA"],
        r"Microsoft\Windows\Start Menu\Programs"
    )

]

for folder in start_folders:

    if not os.path.exists(folder):
        continue

    for root, dirs, files in os.walk(folder):

        for file in files:

            if file.endswith(".lnk"):

                name = os.path.splitext(file)[0]

                path = os.path.join(root, file)

                add_app(name, "shortcut", path)


# ---------------------------------------------------
# Scan Desktop Shortcuts
# ---------------------------------------------------
desktop_folders = [

    os.path.join(os.environ["PUBLIC"], "Desktop"),

    os.path.join(os.environ["USERPROFILE"], "Desktop")

]

for folder in desktop_folders:

    if not os.path.exists(folder):
        continue

    for file in os.listdir(folder):

        if file.endswith(".lnk"):

            name = os.path.splitext(file)[0]

            path = os.path.join(folder, file)

            add_app(name, "shortcut", path)


# ---------------------------------------------------
# Registry Scan
# ---------------------------------------------------
registry_paths = [

    (
        winreg.HKEY_LOCAL_MACHINE,
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
    ),

    (
        winreg.HKEY_LOCAL_MACHINE,
        r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
    ),

    (
        winreg.HKEY_CURRENT_USER,
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
    )

]

for hive, reg_path in registry_paths:

    try:

        key = winreg.OpenKey(hive, reg_path)

    except:

        continue

    count = winreg.QueryInfoKey(key)[0]

    for i in range(count):

        try:

            sub = winreg.OpenKey(key, winreg.EnumKey(key, i))

            name = winreg.QueryValueEx(sub, "DisplayName")[0]

        except:

            continue

        exe = None

        try:
            exe = winreg.QueryValueEx(sub, "DisplayIcon")[0]
        except:
            pass

        if exe:

            exe = exe.split(",")[0]

            if os.path.exists(exe):

                add_app(name, "exe", exe)

                continue

        try:

            install = winreg.QueryValueEx(sub, "InstallLocation")[0]

        except:

            install = ""

        if install and os.path.exists(install):

            add_app(name, "folder", install)


# ---------------------------------------------------
# Microsoft Store Apps
# ---------------------------------------------------
print("Scanning Windows Apps...")

output = os.popen(
    'powershell "Get-StartApps | ConvertTo-Json"'
).read()

try:

    data = json.loads(output)

    if isinstance(data, dict):
        data = [data]

    for app in data:

        try:

            add_app(
                app["Name"],
                "uwp",
                app["AppID"]
            )

        except:
            pass

except:

    pass


# ---------------------------------------------------
# Save Database
# ---------------------------------------------------
with open(
    "app_database.json",
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        apps,
        f,
        indent=4
    )

print()

print("="*50)

print("Applications Found :", len(apps))

print("Database Created Successfully")

print("="*50)