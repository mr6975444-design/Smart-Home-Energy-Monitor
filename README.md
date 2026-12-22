# Smart Home Energy Monitoring System

## 1. Project Overview

The Smart Home Energy Monitoring System is a software-based project designed to monitor and visualize household electricity consumption.

The system generates simulated electrical readings for different household appliances, transfers the readings using MQTT communication, stores the data in a CSV database, and displays the results through an interactive Streamlit dashboard.

**Note:** This is a software prototype. It uses simulated readings rather than physical electricity meters or sensors.

## 2. Project Objectives

- Monitor simulated household electricity consumption.
- Calculate voltage, current, power, and energy usage.
- Enable communication using the MQTT protocol.
- Store energy readings in a CSV file.
- Display real-time energy information through a dashboard.
- Estimate electricity costs.
- Identify high-power consumption and provide energy-saving recommendations.

## 3. System Architecture

The system follows this data flow:

```mermaid
flowchart TD
    A["Energy Simulator<br/>simulator.py"] --> B["MQTT Publisher<br/>mqtt_publisher.py"]
    B --> C["Mosquitto MQTT Broker"]
    C --> D["MQTT Subscriber<br/>mqtt_subscriber.py"]
    D --> E["CSV Database<br/>database.py"]
    E --> F["Streamlit Dashboard<br/>app.py"]
    F --> G["Energy Charts and Reports"]
```

### Architecture Explanation

1. **Energy Simulator:** Generates simulated readings for household appliances.
2. **MQTT Publisher:** Sends the generated readings to the MQTT broker.
3. **MQTT Broker:** Mosquitto receives and distributes MQTT messages.
4. **MQTT Subscriber:** Receives the readings, validates them, and calculates cumulative energy consumption.
5. **CSV Database:** Stores the readings for future analysis.
6. **Streamlit Dashboard:** Displays energy metrics, charts, costs, and recommendations.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive dashboard |
| Pandas | Data processing |
| NumPy | Numerical operations |
| MQTT | Message communication |
| Mosquitto | MQTT broker |
| Paho-MQTT | Python MQTT client |
| CSV | Data storage |
| VS Code | Development environment |

## 5. Project Folder Structure

```text
Smart_Home_Energy_Monitor/
│
├── app.py
├── simulator.py
├── mqtt_publisher.py
├── mqtt_subscriber.py
├── database.py
├── requirements.txt
├── README.md
│
└── data/
    └── energy_data.csv
```

## 6. Main Features

### Energy Simulation
Generates simulated electricity consumption readings for:
- Fan
- LED Light
- Refrigerator
- Television
- Air Conditioner

### MQTT Communication
Uses the MQTT protocol to transfer energy readings between the publisher and subscriber.

### Data Storage
Stores readings in a CSV file, including:
- Timestamp
- Voltage
- Current
- Power
- Energy consumption
- Appliance-wise consumption

### Interactive Dashboard
Displays:
- Voltage
- Current
- Total power
- Cumulative energy consumption
- Estimated electricity cost
- Power consumption history
- Appliance-wise consumption
- Daily energy analysis
- Monthly bill estimate
- High-power consumption alerts
- Energy-saving recommendations

## 7. Installation and Setup

### Requirements

- macOS, Windows, or Linux
- Python 3.11 or compatible Python version
- Visual Studio Code
- Mosquitto MQTT broker

### Install Python Packages

Run:

```bash
python3 -m pip install streamlit pandas numpy paho-mqtt
```

### Install Mosquitto on macOS

If using MacPorts:

```bash
sudo port install mosquitto
sudo port load mosquitto
```

## 8. How to Run the Project

Open three terminal windows in the project folder.

### Terminal 1: Start MQTT Subscriber

```bash
python3 mqtt_subscriber.py
```

### Terminal 2: Start MQTT Publisher

```bash
python3 mqtt_publisher.py
```

### Terminal 3: Start Streamlit Dashboard

```bash
streamlit run app.py
```

The dashboard will open in your web browser.

To stop a running process, press `Control + C` in its terminal.

## 9. MQTT Configuration

The project uses the following MQTT configuration:

- Broker: localhost
- Port: 1883
- Publisher topic: `home/energy/node1/c1`
- Subscriber topic: `home/energy/#`

The subscriber listens for messages under the `home/energy/` topic hierarchy.

## 10. Energy Calculation

Electrical power is calculated using:

\[
P = V \times I
\]

Where:

- P = Power in watts
- V = Voltage in volts
- I = Current in amperes

Energy consumption is calculated from power over time.

\[
E = \frac{P \times t}{3,600,000}
\]

Where:

- E = Energy in kWh
- P = Power in watts
- t = Time in seconds

The electricity cost is estimated using:

\[
Cost = Energy \times Tariff
\]

## 11. Limitations

- The project uses simulated readings rather than physical sensors.
- The displayed voltage, current, and power are not actual household meter measurements.
- Electricity costs are estimates based on the selected tariff.
- Monthly estimates are projections based on the available recorded data.
- Actual electricity bills may differ because of tariffs, taxes, fixed charges, and other adjustments.

## 12. Future Enhancements

- Integrate physical voltage and current sensors.
- Connect an ESP32 or other IoT microcontroller.
- Add cloud-based energy data storage.
- Develop a mobile application.
- Add appliance scheduling and automated energy management.
- Introduce machine-learning-based consumption predictions.

## 13. Conclusion

The Smart Home Energy Monitoring System demonstrates how Python, MQTT communication, data storage, and interactive visualization can work together to create an energy-monitoring prototype.

The project provides a foundation for developing a real IoT-based home energy monitoring solution.