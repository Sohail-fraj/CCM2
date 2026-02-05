from google.cloud import pubsub_v1      # pip install google-cloud-pubsub
import glob                             # for searching for json key file
import json
import os

# Search the current directory for the JSON file (service account key)
# and set GOOGLE_APPLICATION_CREDENTIALS environment variable.
files = glob.glob("*.json")
if not files:
    raise FileNotFoundError("No service account JSON file found in this folder.")
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = files[0]

# Set the project_id with your project ID
project_id = "vertical-idea-485823-p0"  

topic_name = "smartMeterReadings"          
subscription_id = "smartMeterReadings-sub" 

subscriber = pubsub_v1.SubscriberClient()
subscription_path = subscriber.subscription_path(project_id, subscription_id)

print(f"Listening for messages on {subscription_path}..\n")

def callback(message: pubsub_v1.subscriber.message.Message) -> None:
    try:
        # Deserialize bytes -> dict
        record_dict = json.loads(message.data.decode("utf-8"))

        # Print the values of the dictionary
        print("Consumed record:")
        for k, v in record_dict.items():
            print(f"  {k}: {v}")
        print()

        message.ack()
    except Exception as e:
        print(f"Error processing message: {e}")
        message.nack()

with subscriber:
    streaming_pull_future = subscriber.subscribe(subscription_path, callback=callback)
    try:
        streaming_pull_future.result()
    except KeyboardInterrupt:
        streaming_pull_future.cancel()
