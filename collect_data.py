import csv
import os
import time
import serial

SERIAL_PORT = "/dev/cu.usbserial-10"
BAUD_RATE = 9600

CSV_FILE = "blink_data.csv"

arduino = serial.Serial(
    SERIAL_PORT,
    BAUD_RATE,
    timeout=0.1
)

time.sleep(2)

print("====================================")
print("       iBLINK ML DATA COLLECTOR")
print("====================================")
print()
print("1 = LIGHT")
print("2 = FAN")
print("3 = UNKNOWN")
print("Q = QUIT")
print()


def collect(label):

    print()
    print("------------------------------------")
    print("Training label:", label)
    print("------------------------------------")

    print("Perform your blink pattern NOW.")

    events = []

    start_time = time.time()

    while time.time() - start_time < 5:

        if arduino.in_waiting:

            message = (
                arduino.readline()
                .decode(errors="ignore")
                .strip()
            )

            if message.startswith("BLINK_DURATION:"):

                duration = float(
                    message.split(":")[1]
                )

                timestamp = time.time()

                events.append(
                    (duration, timestamp)
                )

                print(
                    f"Blink {len(events)}: "
                    f"{duration:.0f} ms"
                )

        time.sleep(0.01)


    if len(events) == 0:

        print("No blink detected.")

        return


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


    row = [
        count,
        duration1,
        duration2,
        duration3,
        average_duration,
        interval1,
        interval2,
        average_interval,
        label
    ]


    file_exists = os.path.exists(
        CSV_FILE
    )


    with open(
        CSV_FILE,
        "a",
        newline=""
    ) as file:

        writer = csv.writer(file)

        if not file_exists:

            writer.writerow([
                "blink_count",
                "duration1",
                "duration2",
                "duration3",
                "average_duration",
                "interval1",
                "interval2",
                "average_interval",
                "label"
            ])

        writer.writerow(row)


    print()
    print("✓ Training example saved.")


while True:

    choice = input(
        "\nChoose 1, 2, 3 or Q: "
    ).strip().upper()


    if choice == "Q":

        break


    if choice == "1":

        collect("LIGHT")


    elif choice == "2":

        collect("FAN")


    elif choice == "3":

        collect("UNKNOWN")


    else:

        print("Invalid choice.")


arduino.close()

print()
print("Data collection finished.")