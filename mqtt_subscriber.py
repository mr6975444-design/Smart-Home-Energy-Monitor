
import json
import math
import paho.mqtt.client as mqtt

from database import save_reading, get_readings


# ==================================================
# MQTT CONFIGURATION
# ==================================================

BROKER = "localhost"
PORT = 1883
TOPIC = "home/energy/#"


# ==================================================
# ENERGY CALCULATION INITIALIZATION
# ==================================================

# Continue cumulative energy from the last saved reading.

records = get_readings()

if records:

    try:
        cumulative_energy_kwh = float(
            records[-1].get("Energy_kWh", 0)
        )

        if not math.isfinite(cumulative_energy_kwh):
            cumulative_energy_kwh = 0.0

    except (ValueError, TypeError):
        cumulative_energy_kwh = 0.0

else:

    cumulative_energy_kwh = 0.0


previous_timestamp = None
previous_power = None


# ==================================================
# CONNECTION CALLBACK
# ==================================================

def on_connect(client, userdata, flags, reason_code, properties):

    global previous_timestamp, previous_power

    if reason_code == 0:

        print("\nConnected to MQTT Broker!")

        # Subscribe to energy messages
        client.subscribe(TOPIC)

        print("Subscribed to:", TOPIC)

        # Reset integration baseline after reconnection.
        # This avoids estimating energy across a disconnection.
        previous_timestamp = None
        previous_power = None

    else:

        print("MQTT connection failed:", reason_code)


# ==================================================
# DISCONNECTION CALLBACK
# ==================================================

def on_disconnect(
    client,
    userdata,
    disconnect_flags,
    reason_code,
    properties
):

    if reason_code != 0:

        print(
            "\nMQTT connection lost. "
            "Attempting to reconnect..."
        )

    else:

        print("\nDisconnected from MQTT Broker.")


# ==================================================
# MESSAGE RECEIVING CALLBACK
# ==================================================

def on_message(client, userdata, msg):

    global cumulative_energy_kwh
    global previous_timestamp, previous_power

    try:

        # Decode incoming MQTT message
        data = json.loads(
            msg.payload.decode("utf-8")
        )

        # Validate required values
        timestamp = float(data["timestamp"])
        power = float(data["power"])
        voltage = float(data["voltage"])
        current = float(data["current"])

        values = [
            timestamp,
            power,
            voltage,
            current
        ]

        if not all(math.isfinite(value) for value in values):

            print("Invalid message: Non-finite numerical value.")
            return

        if power < 0 or voltage < 0 or current < 0:

            print("Invalid message: Negative electrical reading.")
            return

        # Check appliance data
        appliances = data.get("appliances", {})

        if not isinstance(appliances, dict):

            print("Invalid appliance data. Using an empty dictionary.")
            appliances = {}

        # Validate appliance power values
        for appliance, appliance_power in appliances.items():

            try:

                appliance_power = float(appliance_power)

                if (
                    not math.isfinite(appliance_power)
                    or appliance_power < 0
                ):

                    raise ValueError

                appliances[appliance] = appliance_power

            except (ValueError, TypeError):

                print(
                    "Invalid appliance reading:",
                    appliance
                )

                return

        data["appliances"] = appliances

        # ==================================================
        # ENERGY CALCULATION
        # ==================================================

        if previous_timestamp is not None:

            elapsed = timestamp - previous_timestamp

            if elapsed <= 0:

                print(
                    "Duplicate or outdated reading ignored."
                )

                return

            # Trapezoidal integration
            energy_wh = (
                (previous_power + power) / 2
            ) * elapsed

            energy_kwh = energy_wh / 3_600_000

            cumulative_energy_kwh += energy_kwh

        # Update previous values
        previous_timestamp = timestamp
        previous_power = power

        # Attach cumulative energy
        data["energy_kwh"] = cumulative_energy_kwh

        # ==================================================
        # DISPLAY RECEIVED DATA
        # ==================================================

        print("\nReceived Energy Data")
        print("------------------------------")

        print(
            "Voltage:",
            voltage,
            "V"
        )

        print(
            "Current:",
            current,
            "A"
        )

        print(
            "Power:",
            power,
            "W"
        )

        print(
            "Energy:",
            round(cumulative_energy_kwh, 6),
            "kWh"
        )

        print(
            "Appliances:",
            len(appliances)
        )

        # ==================================================
        # SAVE TO CSV DATABASE
        # ==================================================

        save_reading(data)

    except json.JSONDecodeError:

        print("Invalid MQTT message: JSON decoding failed.")

    except UnicodeDecodeError:

        print("Invalid MQTT message: Unable to decode text.")

    except (KeyError, ValueError, TypeError) as error:

        print("Invalid MQTT message:", error)

    except OSError as error:

        print("Database or file error:", error)

    except Exception as error:

        print("Unexpected message processing error:", error)


# ==================================================
# CREATE MQTT CLIENT
# ==================================================

client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="energy_subscriber"
)

client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.on_message = on_message

# Automatically retry connections
client.reconnect_delay_set(
    min_delay=1,
    max_delay=30
)


# ==================================================
# START MQTT SUBSCRIBER
# ==================================================

print("====================================")
print(" SMART HOME ENERGY MONITOR")
print(" MQTT SUBSCRIBER")
print("====================================")

print("Broker:", BROKER)
print("Port:", PORT)
print("Topic:", TOPIC)

print("\nConnecting to MQTT Broker...")

try:

    # Connect asynchronously so the network loop
    # can retry if the broker is temporarily unavailable.
    client.connect_async(
        BROKER,
        PORT,
        60
    )

    client.loop_forever(
        retry_first_connection=True
    )

except KeyboardInterrupt:

    print("\nSubscriber stopped by user.")

finally:

    client.disconnect()

    print("MQTT Subscriber closed.")
