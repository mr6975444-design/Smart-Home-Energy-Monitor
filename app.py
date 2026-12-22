
import streamlit as st
import pandas as pd
import time
import os
import json

from database import get_readings


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Smart Home Energy Monitor",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ Smart Home Energy Monitoring System")

st.caption(
    "IoT-Based Smart Electricity Monitoring Dashboard"
)

st.info(
    "Demonstration Mode: All readings are simulated "
    "and received through MQTT."
)


# ==================================================
# SIDEBAR SETTINGS
# ==================================================

st.sidebar.header("Settings")

threshold = st.sidebar.slider(
    "Power Alert Threshold (W)",
    min_value=100,
    max_value=3000,
    value=1500
)

tariff = st.sidebar.number_input(
    "Electricity Price (₹/kWh)",
    min_value=1.0,
    value=8.0,
    step=0.5
)

auto_refresh = st.sidebar.toggle(
    "Enable Live Dashboard",
    value=True
)


# ==================================================
# LOAD ENERGY DATABASE
# ==================================================

records = get_readings()

if records:

    df = pd.DataFrame(records)

    # Convert numerical columns
    numeric_columns = [
        "Voltage",
        "Current",
        "Power",
        "Energy_kWh"
    ]

    for column in numeric_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # Convert timestamps
    df["Timestamp"] = pd.to_datetime(
        df["Timestamp"],
        errors="coerce"
    )

    df = df.dropna(
        subset=[
            "Timestamp",
            "Power",
            "Energy_kWh"
        ]
    )

    df = df.sort_values("Timestamp")

    if not df.empty:

        latest = df.iloc[-1]


        # ==================================================
        # 1. LIVE ENERGY MONITORING
        # ==================================================

        st.subheader("Live Energy Monitoring")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Voltage",
            f"{latest['Voltage']:.2f} V"
        )

        col2.metric(
            "Current",
            f"{latest['Current']:.2f} A"
        )

        col3.metric(
            "Power",
            f"{latest['Power']:.2f} W"
        )

        col4.metric(
            "Energy",
            f"{latest['Energy_kWh']:.5f} kWh"
        )


        # ==================================================
        # 2. ELECTRICITY COST
        # ==================================================

        estimated_cost = (
            latest["Energy_kWh"] * tariff
        )

        st.metric(
            "Estimated Electricity Cost",
            f"₹{estimated_cost:.2f}"
        )


        # ==================================================
        # 3. POWER CONSUMPTION ALERT
        # ==================================================

        if latest["Power"] > threshold:

            st.error(
                "⚠️ High Power Consumption Alert!"
            )

        else:

            st.success(
                "Normal Power Consumption"
            )


        # ==================================================
        # 4. POWER CONSUMPTION HISTORY
        # ==================================================

        st.subheader("Power Consumption History")

        history = df.tail(200)

        st.line_chart(
            history.set_index("Timestamp")["Power"]
        )


        # ==================================================
        # 5. APPLIANCE-WISE POWER CONSUMPTION
        # ==================================================

        st.subheader(
            "Appliance-wise Power Consumption"
        )

        appliance_data = {}

        if "Appliances" in df.columns:

            try:

                appliance_data = json.loads(
                    latest["Appliances"]
                )

                appliance_df = pd.DataFrame(
                    list(appliance_data.items()),
                    columns=[
                        "Appliance",
                        "Power (W)"
                    ]
                )

                appliance_df["Power (W)"] = pd.to_numeric(
                    appliance_df["Power (W)"],
                    errors="coerce"
                )

                appliance_df = appliance_df.dropna()

                st.bar_chart(
                    appliance_df,
                    x="Appliance",
                    y="Power (W)"
                )

            except (ValueError, TypeError, KeyError):

                st.warning(
                    "Appliance data is not available yet."
                )

        else:

            st.warning(
                "Appliance data is not available."
            )


        # ==================================================
        # 6. DAILY ENERGY CONSUMPTION
        # ==================================================

        st.subheader(
            "Daily Energy Consumption Analysis"
        )

        daily_df = df.copy()

        daily_df = daily_df.sort_values(
            "Timestamp"
        )

        daily_df["Date"] = (
            daily_df["Timestamp"].dt.date
        )

        # Calculate difference from the previous reading.
        # This includes the first reading of each day.
        daily_df["Previous Energy"] = (
            daily_df["Energy_kWh"].shift(1)
        )

        # Use zero for the first reading in the entire dataset.
        daily_df["Previous Energy"] = (
            daily_df["Previous Energy"].fillna(0)
        )

        daily_df["Energy Difference"] = (
            daily_df["Energy_kWh"]
            - daily_df["Previous Energy"]
        ).clip(lower=0)

        daily_usage = (
            daily_df.groupby("Date")["Energy Difference"]
            .sum()
            .reset_index()
        )

        daily_usage = daily_usage.rename(
            columns={
                "Energy Difference": "Daily Energy (kWh)"
            }
        )

        # Calculate daily electricity cost
        daily_usage["Daily Cost (₹)"] = (
            daily_usage["Daily Energy (kWh)"]
            * tariff
        )

        # Daily summary
        total_daily_energy = (
            daily_usage["Daily Energy (kWh)"].sum()
        )

        total_daily_cost = (
            daily_usage["Daily Cost (₹)"].sum()
        )

        day_col1, day_col2 = st.columns(2)

        day_col1.metric(
            "Total Daily Energy",
            f"{total_daily_energy:.5f} kWh"
        )

        day_col2.metric(
            "Total Daily Electricity Cost",
            f"₹{total_daily_cost:.2f}"
        )


        # ==================================================
        # 7. DAILY ENERGY USAGE CHART
        # ==================================================

        st.subheader("Daily Energy Usage Chart")

        st.bar_chart(
            daily_usage,
            x="Date",
            y="Daily Energy (kWh)"
        )


        # ==================================================
        # 8. DAILY ELECTRICITY COST REPORT
        # ==================================================

        st.subheader(
            "Daily Electricity Cost Report"
        )

        st.dataframe(
            daily_usage[
                [
                    "Date",
                    "Daily Energy (kWh)",
                    "Daily Cost (₹)"
                ]
            ],
            use_container_width=True
        )


        # ==================================================
        # 9. MONTHLY ELECTRICITY BILL ESTIMATOR
        # ==================================================

        st.subheader(
            "Monthly Electricity Bill Estimator"
        )

        average_daily_energy = (
            daily_usage["Daily Energy (kWh)"].mean()
        )

        monthly_energy = (
            average_daily_energy * 30
        )

        monthly_bill = (
            monthly_energy * tariff
        )

        month_col1, month_col2, month_col3 = st.columns(3)

        month_col1.metric(
            "Average Daily Usage",
            f"{average_daily_energy:.5f} kWh"
        )

        month_col2.metric(
            "Estimated Monthly Usage",
            f"{monthly_energy:.3f} kWh"
        )

        month_col3.metric(
            "Estimated Monthly Bill",
            f"₹{monthly_bill:.2f}"
        )

        st.caption(
            "Estimate based on recorded daily consumption "
            "and a 30-day billing period. This is a preliminary "
            "estimate because the available data may cover "
            "only part of a day or a limited number of days."
        )


        # ==================================================
        # 10. DAILY ELECTRICITY COST COMPARISON
        # ==================================================

        st.subheader(
            "Daily Electricity Cost Comparison"
        )

        st.bar_chart(
            daily_usage,
            x="Date",
            y="Daily Cost (₹)"
        )


        # ==================================================
        # 11. SMART ENERGY SAVING RECOMMENDATIONS
        # ==================================================

        st.subheader(
            "Smart Energy Saving Recommendations"
        )

        if appliance_data:

            recommendation_df = pd.DataFrame(
                list(appliance_data.items()),
                columns=[
                    "Appliance",
                    "Power (W)"
                ]
            )

            recommendation_df["Power (W)"] = pd.to_numeric(
                recommendation_df["Power (W)"],
                errors="coerce"
            )

            recommendation_df = recommendation_df.dropna()

            recommendation_df = recommendation_df.sort_values(
                by="Power (W)",
                ascending=False
            )

            if not recommendation_df.empty:

                st.write(
                    "Your highest power-consuming appliances:"
                )

                st.dataframe(
                    recommendation_df,
                    use_container_width=True
                )

                highest_appliance = recommendation_df.iloc[0]

                st.info(
                    f"{highest_appliance['Appliance']} is currently "
                    f"using the most power at "
                    f"{highest_appliance['Power (W)']:.2f} W."
                )

                recommendations = {

                    "Air Conditioner":
                        "Use an appropriate temperature setting "
                        "and switch it off when cooling is not needed.",

                    "Refrigerator":
                        "Avoid keeping the refrigerator door open "
                        "for long periods.",

                    "Television":
                        "Switch off the television when nobody is watching.",

                    "Fan":
                        "Switch off fans in unoccupied rooms.",

                    "LED Light":
                        "Turn off lights when natural lighting is sufficient."
                }

                st.write(
                    "Recommended energy-saving actions:"
                )

                for appliance in recommendation_df["Appliance"]:

                    if appliance in recommendations:

                        st.markdown(
                            f"- **{appliance}:** "
                            f"{recommendations[appliance]}"
                        )

            else:

                st.warning(
                    "Valid appliance readings are not available."
                )

        else:

            st.warning(
                "Appliance recommendations are unavailable."
            )


        # ==================================================
        # 12. SAVED ENERGY DATA
        # ==================================================

        st.subheader("Saved Energy Data")

        st.dataframe(
            df.tail(20),
            use_container_width=True
        )


        # ==================================================
        # 13. DOWNLOAD CSV REPORT
        # ==================================================

        file_path = "data/energy_data.csv"

        if os.path.exists(file_path):

            with open(file_path, "rb") as file:

                st.download_button(
                    label="📥 Download CSV Report",
                    data=file,
                    file_name="energy_data.csv",
                    mime="text/csv"
                )


    else:

        st.warning(
            "No valid energy readings are available."
        )

else:

    st.warning(
        "No MQTT readings found. "
        "Start the MQTT publisher and subscriber first."
    )


# ==================================================
# AUTOMATIC DASHBOARD REFRESH
# ==================================================

if auto_refresh:

    time.sleep(2)

    st.rerun()
