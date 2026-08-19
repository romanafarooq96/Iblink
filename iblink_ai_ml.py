import os
import time
import serial
import joblib
import numpy as np

SERIAL_PORT = "/dev/cu.usbserial-10"
BAUD_RATE = 9600

MODEL_FILE = "blink_model.joblib"

COMMAND_WINDOW = 2.0
MIN_BLINK_GAP = 0.30
CONFIDENCE_THRESHOLD = 70


# ============================================================
# LOAD MODEL
# ============================================================

if not os.path.exists(MODEL_FILE):

    print("ML model not found.")
    print("Run train_model.py first.")
    exit()


model = joblib.load(MODEL_FILE)

print("ML model loaded.")
print("Classes:", list(model.classes_))


# ============================================================
# ARDUINO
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

blink_events = []

last_blink_time = 0


# ============================================================
# SEND COMMAND
# ============================================================

def send_command(command):

    print()
    print("AI → ARDUINO:", command)

    arduino.write(
        (command + "\n").encode()
    )


# ============================================================
# CREATE FEATURES
# ============================================================

def create_features(events):

    durations = [
        event[0]
        for event in events
    ]

    timestamps = [
        event[1]
        for event in events
    ]

    intervals = []

    for i in range(1, len(timestamps)):

        intervals.append(
            timestamps[i] -
            timestamps[i - 1]
        )

    count = len(events)

    duration1 = (
        durations[0]
        if count >= 1
        else 0
    )

    duration2 = (
        durations[1]
        if count >= 2
        else 0
    )

    duration3 = (
        durations[2]
        if count >= 3
        else 0
    )

    average_duration = (
        sum(durations) /
        len(durations)
    )

    interval1 = (
        intervals[0]
        if len(intervals) >= 1
        else 0
    )

    interval2 = (
        intervals[1]
        if len(intervals) >= 2
        else 0
    )

    average_interval = (

        sum(intervals) /
        len(intervals)

        if intervals

        else 0
    )

    return [[
        count,
        duration1,
        duration2,
        duration3,
        average_duration,
        interval1,
        interval2,
        average_interval
    ]]


# ============================================================
# START
# ============================================================

print()
print("========================================")
print("             iBLINK AI")
print("========================================")
print()
print("ML blink-intent detection ACTIVE")
print()
print("2-blink pattern → LIGHT")
print("3-blink pattern → FAN")
print("Other patterns  → UNKNOWN")
print()
print("Waiting for blink...")
print()


# ============================================================
# MAIN LOOP
# ============================================================

try:

    while True:

        # ----------------------------------------------------
        # READ ARDUINO
        # ----------------------------------------------------

        if arduino.in_waiting:

            message = (
                arduino
                .readline()
                .decode(errors="ignore")
                .strip()
            )

            if message.startswith(
                "BLINK_DURATION:"
            ):

                duration = float(
                    message.split(":")[1]
                )

                now = time.time()

                # Prevent duplicate sensor readings
                if (
                    now -
                    last_blink_time
                    <
                    MIN_BLINK_GAP
                ):
                    continue

                blink_events.append(
                    (duration, now)
                )

                last_blink_time = now

                print()
                print("👁 BLINK DETECTED")
                print(
                    "Duration:",
                    round(duration, 1),
                    "ms"
                )

                print(
                    "Blink count:",
                    len(blink_events)
                )


        # ----------------------------------------------------
        # PATTERN FINISHED
        # ----------------------------------------------------

        if (

            blink_events

            and

            time.time() -
            last_blink_time
            >
            COMMAND_WINDOW

        ):

            features = create_features(
                blink_events
            )


            # ------------------------------------------------
            # ML PREDICTION
            # ------------------------------------------------

            prediction = model.predict(
                features
            )[0]


            probabilities = (
                model.predict_proba(
                    features
                )[0]
            )


            confidence = (
                max(probabilities)
                * 100
            )


            # ------------------------------------------------
            # INFORMATION
            # ------------------------------------------------

            durations = [
                event[0]
                for event in blink_events
            ]

            timestamps = [
                event[1]
                for event in blink_events
            ]

            intervals = [

                timestamps[i] -
                timestamps[i - 1]

                for i in range(
                    1,
                    len(timestamps)
                )
            ]


            average_duration = (
                sum(durations) /
                len(durations)
            )


            average_interval = (

                sum(intervals) /
                len(intervals)

                if intervals

                else 0
            )


            # ------------------------------------------------
            # DISPLAY AI RESULT
            # ------------------------------------------------

            print()
            print("========================================")
            print("              iBLINK AI")
            print("========================================")

            print()

            print(
                "Pattern detected:",
                len(blink_events),
                "BLINK(S)"
            )

            print(
                "Blink duration:",
                round(
                    average_duration
                ),
                "ms"
            )

            print(
                "Inter-blink interval:",
                round(
                    average_interval,
                    3
                ),
                "s"
            )

            print()

            print(
                "Predicted intent:",
                prediction
            )

            print(
                "Confidence:",
                round(
                    confidence,
                    1
                ),
                "%"
            )


            # ------------------------------------------------
            # COMMAND
            # ------------------------------------------------

            if (

                confidence >=
                CONFIDENCE_THRESHOLD

                and

                prediction ==
                "LIGHT"

            ):

                print()
                print(
                    "✓ COMMAND ACCEPTED"
                )

                print(
                    "→ LED ON"
                )

                send_command(
                    "LED_ON"
                )


            elif (

                confidence >=
                CONFIDENCE_THRESHOLD

                and

                prediction ==
                "FAN"

            ):

                print()
                print(
                    "✓ COMMAND ACCEPTED"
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
                    "✕ COMMAND IGNORED"
                )

                print(
                    "Pattern classified as UNKNOWN."
                )


            # ------------------------------------------------
            # RESET
            # ------------------------------------------------

            blink_events.clear()

            print()
            print(
                "Waiting for blink..."
            )


        time.sleep(0.01)


except KeyboardInterrupt:

    print()
    print("Stopping iBLINK AI...")


finally:

    arduino.close()

    print(
        "Arduino connection closed."
    )
