from pathlib import Path
from databricks.sdk import WorkspaceClient

LOCAL_DIR = Path("/home/fred/raw plant data")
REMOTE_DIR = "/Volumes/plant_data/default/plantvolume"
SENT_LOG = Path("/home/fred/pmon/raspberry_pi/uploaded_files.txt")


def load_sent_files():
    if not SENT_LOG.exists():
        return set()
    return set(line.strip() for line in SENT_LOG.read_text().splitlines() if line.strip())


def mark_as_sent(filename):
    with SENT_LOG.open("a") as f:
        f.write(filename + "\n")


def main():
    sent_files = load_sent_files()
    csv_files = sorted(LOCAL_DIR.glob("*.csv"))

    if not csv_files:
        print("No CSV files found.")
        return

    w = WorkspaceClient()
    uploaded_count = 0

    for file_path in csv_files:
        filename = file_path.name

        if filename in sent_files:
            print(f"Skipping already uploaded file: {filename}")
            continue

        remote_file = f"{REMOTE_DIR}/{filename}"

        try:
            w.files.upload_from(remote_file, str(file_path), overwrite=True)
            mark_as_sent(filename)
            print(f"Uploaded: {filename}")
            uploaded_count += 1
        except Exception as e:
            print(f"Failed to upload {filename}: {e}")

    print(f"Done. Uploaded {uploaded_count} new file(s).")


if __name__ == "__main__":
    main()
