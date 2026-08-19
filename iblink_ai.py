import serial
import time

# ============================================================
# SETTINGS
# ============================================================

SERIAL_PORT = "/dev/cu.usbserial-10"
BAUD_RATE = 9600

# ============================================================
# CONNECT TO ARDUINO
# ============================================================

print("Connecting to Arduino...")

try:
    arduino = serial.Serial(
        SERIAL_PORT,
        BAUD_RATE,
        timeout=0.1
    )

    time.sleep(2)

    print("Arduino connected!")
    print("Port:", SERIAL_PORT)

except Exception as e:

    print("Could not connect to Arduino.")
    print(e)
    exit()


# ============================================================
# VARIABLES
# ============================================================

blink_count = 0

last_blink_time = 0

COMMAND_WINDOW = 2.0

led_state = False

fan_state = False


# ============================================================
# SEND COMMAND
# ============================================================

def send_command(command):

    print("AI COMMAND:", command)

    arduino.write(
        (command + "\n").encode()
    )


# ============================================================
# SYSTEM START
# ============================================================

print()
print("======================================")
print("              iBLINK")
print("======================================")
print()
print("IR SENSOR MONITORING ACTIVE")
print()
print("2 BLINKS  → LED")
print("3 BLINKS  → FAN")
print()
print("Waiting for blink...")
print()


# ============================================================
# MAIN LOOP
# ============================================================

while True:

    # --------------------------------------------------------
    # READ DATA FROM ARDUINO
    # --------------------------------------------------------

    if arduino.in_waiting:

        message = (
            arduino.readline()
            .decode(
                errors="ignore"
            )
            .strip()
        )


        # ----------------------------------------------------
        # BLINK DETECTED
        # ----------------------------------------------------

        if message.startswith(
            "BLINK_DURATION:"
        ):

            try:

                duration = float(
                    message.split(":")[1]
                )

            except:

                continue


            current_time = time.time()


            # ------------------------------------------------
            # DISPLAY BLINK
            # ------------------------------------------------

            print()
            print(
                "👁️ BLINK DETECTED"
            )

            print(
                "Duration:",
                duration,
                "ms"
            )


            # ------------------------------------------------
            # COUNT BLINK
            # ------------------------------------------------

            if (
                current_time -
                last_blink_time
                <= COMMAND_WINDOW
            ):

                blink_count += 1

            else:

                blink_count = 1


            last_blink_time = current_time


            print(
                "Blink count:",
                blink_count
            )


    # ========================================================
    # COMMAND PROCESSING
    # ========================================================

    if (

        blink_count > 0

        and

        time.time() -
        last_blink_time
        > COMMAND_WINDOW

    ):


        # ----------------------------------------------------
        # TWO BLINKS → LED
        # ----------------------------------------------------

        if blink_count == 2:

            led_state = not led_state

            if led_state:

                print()
                print(
                    "🤖 AI DECISION:"
                )

                print(
                    "DOUBLE BLINK"
                )

                print(
                    "→ LED ON"
                )

                send_command(
                    "LED_ON"
                )

            else:

                print()
                print(
                    "🤖 AI DECISION:"
                )

                print(
                    "DOUBLE BLINK"
                )

                print(
                    "→ LED OFF"
                )

                send_command(
                    "LED_OFF"
                )


        # ----------------------------------------------------
        # THREE BLINKS → FAN
        # ----------------------------------------------------

        elif blink_count == 3:

            fan_state = not fan_state

            if fan_state:

                print()
                print(
                    "🤖 AI DECISION:"
                )

                print(
                    "TRIPLE BLINK"
                )

                print(
                    "→ FAN ON"
                )

                send_command(
                    "FAN_ON"
                )

            else:

                print()
                print(
                    "🤖 AI DECISION:"
                )

                print(
                    "TRIPLE BLINK"
                )

                print(
                    "→ FAN OFF"
                )

                send_command(
                    "FAN_OFF"
                )


        # ----------------------------------------------------
        # OTHER PATTERNS
        # ----------------------------------------------------

        else:

            print()
            print(
                "Pattern:",
                blink_count,
                "blinks"
            )

            print(
                "No command assigned."
            )


        # Reset

        blink_count = 0


    time.sleep(0.01)