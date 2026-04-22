import os
from datetime import datetime
from typing import Optional

import requests
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

API_URL = "https://api.openweathermap.org/data/2.5/weather"


st.set_page_config(
    page_title="Погода Сейчас",
    page_icon="🌤️",
    layout="centered",
)

st.markdown(
    """
    <style>
      .main-title {
        font-size: 2rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
      }
      .sub-title {
        opacity: 0.9;
        margin-bottom: 1.2rem;
      }
      .result-card {
        border: 1px solid rgba(127, 127, 127, 0.35);
        border-radius: 16px;
        padding: 0.7rem 1rem;
        background: rgba(127, 127, 127, 0.08);
      }
      .status-details {
        margin-top: 0.4rem;
        font-size: 0.84rem;
        line-height: 1.35;
        opacity: 0.95;
        white-space: normal;
        word-break: break-word;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_api_key() -> Optional[str]:
    env_key = os.getenv("OPENWEATHER_API_KEY")
    if env_key:
        return env_key

    try:
        return st.secrets.get("OPENWEATHER_API_KEY")
    except StreamlitSecretNotFoundError:
        return None



def fetch_weather(city: str, api_key: str) -> dict:
    params = {
        "q": city,
        "appid": api_key,
        "units": "metric",
        "lang": "ru",
    }

    response = requests.get(API_URL, params=params, timeout=10)

    if response.status_code == 404:
        raise ValueError("CITY_NOT_FOUND")

    response.raise_for_status()
    payload = response.json()

    if str(payload.get("cod")) == "404":
        raise ValueError("CITY_NOT_FOUND")

    weather_items = payload.get("weather", [])
    descriptions = [
        item.get("description", "").strip().capitalize()
        for item in weather_items
        if item.get("description")
    ]
    full_description = "; ".join(descriptions) if descriptions else "Нет данных"

    feels_like = payload.get("main", {}).get("feels_like")
    wind_speed = payload.get("wind", {}).get("speed")
    pressure = payload.get("main", {}).get("pressure")
    clouds = payload.get("clouds", {}).get("all")
    visibility_m = payload.get("visibility")
    visibility_km = round(visibility_m / 1000, 1) if isinstance(visibility_m, (int, float)) else None

    status_parts = [
        f"Ощущается как {round(feels_like, 1)} °C" if isinstance(feels_like, (int, float)) else "Ощущается как: нет данных",
        f"Ветер {wind_speed} м/с" if isinstance(wind_speed, (int, float)) else "Ветер: нет данных",
        f"Давление {pressure} гПа" if isinstance(pressure, (int, float)) else "Давление: нет данных",
        f"Облачность {clouds} %" if isinstance(clouds, (int, float)) else "Облачность: нет данных",
        f"Видимость {visibility_km} км" if isinstance(visibility_km, (int, float)) else "Видимость: нет данных",
    ]

    weather = {
        "city": payload.get("name", city),
        "country": payload.get("sys", {}).get("country", ""),
        "temp": round(payload["main"]["temp"], 1),
        "humidity": payload["main"]["humidity"],
        "description": descriptions[0] if descriptions else "Нет данных",
        "description_full": f"{full_description}. " + ", ".join(status_parts) + ".",
    }
    return weather


st.markdown('<div class="main-title">Погода прямо сейчас</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">Введите город и нажмите кнопку, чтобы получить свежие данные с OpenWeatherMap.</div>',
    unsafe_allow_html=True,
)

if "selected_city" not in st.session_state:
    st.session_state["selected_city"] = "Москва"

with st.form("weather_form"):
    city = st.text_input(
        "Город",
        placeholder="Например: Москва, Санкт-Петербург, Казань",
        value=st.session_state["selected_city"],
    )
    submitted = st.form_submit_button("Показать погоду", use_container_width=True)

if submitted:
    st.session_state["selected_city"] = city.strip()

target_city = st.session_state.get("selected_city", "").strip()
api_key = get_api_key()

if not api_key:
    st.error("API-ключ OpenWeatherMap не найден.")
    st.info(
        "Добавьте ключ в переменную окружения PowerShell: "
        "`$env:OPENWEATHER_API_KEY=\"ваш_ключ\"`"
    )
    st.stop()

if target_city:
    with st.spinner("Получаем погоду..."):
        try:
            weather = fetch_weather(target_city, api_key)

            st.markdown('<div class="result-card">', unsafe_allow_html=True)
            st.subheader(f"{weather['city']}, {weather['country']}")

            col1, col2, col3 = st.columns(3)
            col1.metric("Температура", f"{weather['temp']} °C")
            col2.metric("Влажность", f"{weather['humidity']} %")
            col3.metric("Состояние", weather["description"])
            st.markdown(
                "**Состояние (подробно):**"
            )
            st.markdown(
                f'<div class="status-details">{weather["description_full"]}</div>',
                unsafe_allow_html=True,
            )

            st.caption(f"Обновлено: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
            st.markdown('</div>', unsafe_allow_html=True)

        except ValueError as error:
            if str(error) == "CITY_NOT_FOUND":
                st.error("Город не найден. Проверьте написание и попробуйте снова.")
            else:
                st.error("Не удалось обработать ответ от сервера погоды.")
        except requests.exceptions.Timeout:
            st.error("Сервер погоды отвечает слишком долго. Попробуйте обновить страницу.")
        except requests.exceptions.RequestException:
            st.error("Ошибка сети или API. Проверьте интернет и корректность API-ключа.")
else:
    st.warning("Введите название города.")

