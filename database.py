
import csv
import os
import json
import math
from datetime import datetime


# ==================================================
# DATABASE CONFIGURATION
# ==================================================

FILE_PATH = "data/energy_data.csv"

CSV_HEADERS = [
    "Timestamp",
    "Voltage",
    "Current",
    "Power",
    "Energy_kWh",
    "Appliances"
]


# ==================================================
# VALIDATE NUMERICAL VALUES
# ==================================================

def validate_number(value, field_name):

    try:
        number = float(value)

        if not math.isfinite(number):
            raise ValueError(
                f"{field_name} must be a finite number."
            )

        return number

    except (ValueError, TypeError):

        raise ValueError(
            f"Invalid value for {field_name}."
        )


# ==================================================
# SAVE ENERGY READING
# ==================================================

def save_reading(data):

    try:

        # Create data directory if missing
        os.makedirs("data", exist_ok=True)

        # Validate required readings
        timestamp = validate_number(
            data["timestamp"],
            "Timestamp"
        )

        voltage = validate_number(
            data["voltage"],
            "Voltage"
        )

        current = validate_number(
            data["current"],
            "Current"
        )

        power = validate_number(
            data["power"],
            "Power"
        )

        energy_kwh = validate_number(
            data.get("energy_kwh", 0),
            "Energy"
        )

        # Reject negative readings
        if min(voltage, current, power, energy_kwh) < 0:

            raise ValueError(
                "Electrical readings cannot be negative."
            )

        # Validate appliance data
        appliances = data.get("appliances", {})

        if not isinstance(appliances, dict):

            raise ValueError(
                "Appliance data must be a dictionary."
            )

        # Convert appliance values to valid numbers
        clean_appliances = {}

        for appliance, appliance_power in appliances.items():

            clean_value = validate_number(
                appliance_power,
                appliance
            )

            if clean_value < 0:

                raise ValueError(
                    f"Negative power reading for {appliance}."
                )

            clean_appliances[str(appliance)] = clean_value

        # Check whether CSV exists and has content
        file_exists = (
            os.path.isfile(FILE_PATH)
            and os.path.getsize(FILE_PATH) > 0
        )

        # Convert timestamp into readable date
        readable_timestamp = datetime.fromtimestamp(
            timestamp
        ).strftime("%Y-%m-%d %H:%M:%S")

        # Write data to CSV
        with open(
            FILE_PATH,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            # Write header for a new or empty file
            if not file_exists:

                writer.writerow(CSV_HEADERS)

            writer.writerow([
                readable_timestamp,
                voltage,
                current,
                power,
                energy_kwh,
                json.dumps(clean_appliances)
            ])

        print("Energy reading saved successfully!")

        return True

    except (ValueError, KeyError, TypeError) as error:

        print("Invalid energy data:", error)

        return False

    except OSError as error:

        print("Database file error:", error)

        return False


# ==================================================
# GET SAVED ENERGY READINGS
# ==================================================

def get_readings():

    if not os.path.exists(FILE_PATH):

        return []

    try:

        with open(
            FILE_PATH,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            # Check CSV headers
            if not reader.fieldnames:

                return []

            missing_headers = [
                header
                for header in CSV_HEADERS
                if header not in reader.fieldnames
            ]

            if missing_headers:

                print(
                    "Database is missing columns:",
                    missing_headers
                )

                return []

            records = list(reader)

            return records

    except (OSError, csv.Error, UnicodeDecodeError) as error:

        print("Unable to read database:", error)

        return []


# ==================================================
# DATABASE TEST
# ==================================================

if __name__ == "__main__":

    print("====================================")
    print(" SMART HOME ENERGY DATABASE")
    print("====================================")

    records = get_readings()

    print(
        "Total saved records:",
        len(records)
    )

    if records:

        print("\nLatest saved reading:")

        print(records[-1])

    else:

        print("\nNo energy records found.")

    print("\nDatabase test completed.")
