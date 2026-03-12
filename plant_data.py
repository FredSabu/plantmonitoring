import os
import time
from datetime import datetime

from plant_monitor import PlantMonitor


INTERVAL_SECONDS = 60
OUTPUT_DIR = "/home/fred/raw plant data"


def get_daily_file_path():
    date_str = datetime.now().strftime("%Y-%m-%d")
    return os.path.join(OUTPUT_DIR, f"{date_str}.csv")


def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def open_daily_file():
    file_path = get_daily_file_path()
    file_exists = os.path.exists(file_path)

    f = open(file_path, "a", buffering=1)
    if not file_exists or os.path.getsize(file_path) == 0:
        f.write("time(s),wetness,temp(C),humidity(%),timestamp\n")

    return f, file_path


def main():
    ensure_output_dir()

    pm = PlantMonitor()
    start_time = time.monotonic()
    next_sample_time = start_time
    current_date = datetime.now().strftime("%Y-%m-%d")
    f, file_path = open_daily_file()

    print(f"Logging started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Writing to: {file_path}")
    print("Press CTRL+C to end logging")

    try:
        while True:
            now = datetime.now()
            today = now.strftime("%Y-%m-%d")

            if today != current_date:
                f.close()
                current_date = today
                f, file_path = open_daily_file()
                print(f"Switched to new file: {file_path}")

            elapsed_time = int(time.monotonic() - start_time)
            wetness = pm.get_wetness()
            temp_c = pm.get_temp()
            humidity = int(pm.get_humidity())
            timestamp = now.strftime("%Y-%m-%d %H:%M:%S")

            line = f"{elapsed_time},{wetness},{temp_c},{humidity},{timestamp}\n"
            f.write(line)
            print(line.strip())

            next_sample_time += INTERVAL_SECONDS
            sleep_time = next_sample_time - time.monotonic()

            if sleep_time > 0:
                time.sleep(sleep_time)
            else:
                next_sample_time = time.monotonic()

    except KeyboardInterrupt:
        f.close()
        print(f"\nLogging ended: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("File closed successfully.")


if __name__ == "__main__":
    main()
