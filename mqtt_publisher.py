
import json
import time
import paho.mqtt.client as mqtt

from simulator import generate_readings

BROKER = "localhost"
PORT = 1883
TOPIC = "home/energy/node1/c1"

client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="energy_publisher"
)

print("Connecting to MQTT Broker...")

client.connect(BROKER, PORT, 60)
client.loop_start()

print("MQTT Publisher Started!")
print("Sending simulated energy readings...\n")

try:
    while True:
        data = generate_readings()

        message = json.dumps(data)

        result = client.publish(TOPIC, message)

        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            print("Published Energy Data:")
            print(message)
            print("-" * 50)

        time.sleep(2)

except KeyboardInterrupt:
    print("\nPublisher stopped.")

finally:
    client.loop_stop()
    client.disconnect()
