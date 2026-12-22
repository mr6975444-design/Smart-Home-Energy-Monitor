
import random
import time
from datetime import datetime

# Virtual household appliances
APPLIANCES = {
    "Fan": 75,
    "LED Light": 15,
    "Refrigerator": 150,
    "Television": 100,
    "Air Conditioner": 1200
}


def generate_readings():

    readings = {}

    # Generate simulated appliance power
    for appliance, rated_power in APPLIANCES.items():

        power = random.uniform(
            rated_power * 0.90,
            rated_power * 1.10
        )

        readings[appliance] = round(power, 2)

    # Calculate total power
    total_power = sum(readings.values())

    # Nominal voltage
    voltage = 230

    # Calculate estimated current
    current = total_power / voltage

    data = {
        "timestamp": time.time(),
        "date": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "voltage": voltage,
        "current": round(current, 2),
        "power": round(total_power, 2),
        "appliances": readings
    }

    return data


# Test simulator independently
if __name__ == "__main__":

    print("SMART HOME ENERGY MONITOR")
    print("-------------------------")

    while True:

        data = generate_readings()

        print("\nNew Energy Reading")
        print("Time:", data["date"])
        print("Voltage:", data["voltage"], "V")
        print("Current:", data["current"], "A")
        print("Total Power:", data["power"], "W")

        print("\nAppliance Consumption:")

        for appliance, power in data["appliances"].items():
            print(appliance, ":", power, "W")

        time.sleep(2)
