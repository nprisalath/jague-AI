import screen_brightness_control as sbc


def brightness_control(command):

    command = command.lower()

    try:

        current = sbc.get_brightness(display=0)[0]

        # -------------------------
        # Increase Brightness
        # -------------------------
        if any(word in command for word in [
            "increase brightness",
            "brightness up",
            "raise brightness",
            "make it brighter"
        ]):

            new = min(current + 10, 100)

            sbc.set_brightness(new)

            return "Increasing brightness, Boss."

        # -------------------------
        # Decrease Brightness
        # -------------------------
        elif any(word in command for word in [
            "decrease brightness",
            "brightness down",
            "lower brightness",
            "reduce brightness",
            "make it darker"
        ]):

            new = max(current - 10, 0)

            sbc.set_brightness(new)

            return "Decreasing brightness, Boss."

        # -------------------------
        # Maximum Brightness
        # -------------------------
        elif any(word in command for word in [
            "maximum brightness",
            "full brightness",
            "max brightness"
        ]):

            sbc.set_brightness(100)

            return "Maximum brightness set, Boss."

        # -------------------------
        # Minimum Brightness
        # -------------------------
        elif any(word in command for word in [
            "minimum brightness",
            "lowest brightness",
            "dim screen"
        ]):

            sbc.set_brightness(0)

            return "Minimum brightness set, Boss."

    except Exception as e:

        print(e)

        return "Sorry Boss. I couldn't control the brightness."

    return None