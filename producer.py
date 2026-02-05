from google.cloud import pubsub_v1      # pip install google-cloud-pubsub
import glob                             # for searching for json key file
import json
import os
import csv
import time

# Search the current directory for the JSON file (service account key)
# and set GOOGLE_APPLICATION_CREDENTIALS environment variable.
files = glob.glob("*.json")
if not files:
    raise FileNotFoundError("No service account JSON file found in this folder.")
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = files[0]

# Set the project_id with your project ID
project_id = "vertical-idea-485823-p0"  

# Create a new topic name that matches your CSV purpose
topic_name = "smartMeterReadings"  

# CSV file name/path
csv_file_path = "Labels.csv"     

# Create a publisher and get topic path
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(project_id, topic_name)
print(f"Publishing CSV records to {topic_path}...\n")

with open(csv_file_path, mode="r", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for row_num, row in enumerate(reader, start=1):
        # row is already a dictionary (column_name -> value)
        record_dict = dict(row)

        # Serialize dict -> JSON bytes
        record_value = json.dumps(record_dict).encode("utf-8")

        try:
            future = publisher.publish(topic_path, record_value)
            future.result()  # ensure publish completed
            print(f"Published row {row_num}: {record_dict}")
        except Exception as e:
            print(f"Failed to publish row {row_num}: {e}")

        time.sleep(0.1)  # small delay (optional)
