from ctypes import POINTER, cast

from comtypes import CLSCTX_ALL
from pycaw.pycaw import (
    AudioUtilities,
    IAudioEndpointVolume,
)


def volume_control(command):

    command = command.lower()

    devices = AudioUtilities.GetSpeakers()

    interface = devices.Activate(
        IAudioEndpointVolume._iid_,
        CLSCTX_ALL,
        None,
    )

    volume = cast(interface, POINTER(IAudioEndpointVolume))

    current = volume.GetMasterVolumeLevelScalar()

    # -------------------------
    # Increase Volume
    # -------------------------
    if any(word in command for word in [
        "increase volume",
        "volume up",
        "raise volume",
        "louder"
    ]):

        current = min(current + 0.1, 1.0)

        volume.SetMasterVolumeLevelScalar(current, None)

        return "Increasing the volume, Boss."

    # -------------------------
    # Decrease Volume
    # -------------------------
    elif any(word in command for word in [
        "decrease volume",
        "volume down",
        "lower volume",
        "reduce volume"
    ]):

        current = max(current - 0.1, 0.0)

        volume.SetMasterVolumeLevelScalar(current, None)

        return "Decreasing the volume, Boss."

    # -------------------------
    # Mute
    # -------------------------
    elif any(word in command for word in [
        "mute",
        "mute volume",
        "silent"
    ]):

        volume.SetMute(1, None)

        return "Volume muted, Boss."

    # -------------------------
    # Unmute
    # -------------------------
    elif any(word in command for word in [
        "unmute",
        "sound on"
    ]):

        volume.SetMute(0, None)

        return "Volume restored, Boss."

    # -------------------------
    # Maximum Volume
    # -------------------------
    elif any(word in command for word in [
        "maximum volume",
        "full volume",
        "max volume"
    ]):

        volume.SetMute(0, None)

        volume.SetMasterVolumeLevelScalar(1.0, None)

        return "Maximum volume set, Boss."

    return None