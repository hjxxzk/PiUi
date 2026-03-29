import streamlit as st
import requests
import json
import pandas as pd
import plotly.express as px
import time

BASE_URL = "http://localhost:7777"
SENSOR_URL = f"{BASE_URL}/sensor"
HISTORY_URL = f"{BASE_URL}/history?limit=20"
HEALTH_URL = f"{BASE_URL}/health"
REFRESH_INTERVAL = 1000000000

st.set_page_config(
    page_title="Monitoring czujnika",
    layout="wide",
)

st.markdown("""
    <style>
        .status-ok {color: green; font-weight: bold;}
        .status-bad {color: red; font-weight: bold;}
    </style>
""", unsafe_allow_html=True)

st.title("🌡️ Monitoring temperatury i wilgotności")
st.caption("Dane z Raspberry Pi")


def load_mock():
    with open("mock_data.json", "r") as f:
        return json.load(f)


def fetch_health():
    return load_mock()["health"]["status"] == "ok"


def fetch_latest():
    return load_mock()["sensor"]


def fetch_history():
    return load_mock()["history"]


status_placeholder = st.empty()
metrics_placeholder = st.empty()
charts_placeholder = st.empty()

while True:
    is_alive = fetch_health()
    latest = fetch_latest()
    history = fetch_history()

    if is_alive:
        status_placeholder.markdown('<p class="status-ok">🟢 Backend działa</p>', unsafe_allow_html=True)
    else:
        status_placeholder.markdown('<p class="status-bad">🔴 Backend niedostępny</p>', unsafe_allow_html=True)

    if latest:
        with metrics_placeholder.container():
            col1, col2 = st.columns(2)
            col1.metric("🌡️ Temperatura (°C)", f"{latest['temperature']:.2f}")
            col2.metric("💧 Wilgotność (%)", f"{latest['humidity']:.2f}")
    else:
        metrics_placeholder.warning("Brak aktualnych danych")

    if history:
        df = pd.DataFrame(history)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')

        with charts_placeholder.container():
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Temperatura")

                fig_temp = px.line(
                    df,
                    x="timestamp",
                    y="temperature"
                )

                fig_temp.update_traces(
                    hovertemplate="<b>%{x|%Y-%m-%d %H:%M:%S}</b><br>Temp: %{y:.2f} °C"
                )

                st.plotly_chart(fig_temp, use_container_width=True)

            with col2:
                st.subheader("Wilgotność")

                fig_hum = px.line(
                    df,
                    x="timestamp",
                    y="humidity"
                )

                fig_hum.update_traces(
                    hovertemplate="<b>%{x|%Y-%m-%d %H:%M:%S}</b><br>Humidity: %{y:.2f} %"
                )

                st.plotly_chart(fig_hum, use_container_width=True)
    else:
        charts_placeholder.warning("Brak danych historycznych")

    time.sleep(REFRESH_INTERVAL)

