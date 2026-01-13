import requests
import json
from pathlib import Path
from weather_data import Weather


def fetch_current_weather(file_path: Path | str, overwrite_loc: bool = False) -> tuple[Weather, str] | None:
    data: dict[str, str] = {}
    write_needed = False

    # Try to get what is needed from JSON
    with open(file_path, "r") as f:
        try:
            data = json.load(f)
        except Exception:
            pass

    # Ask for and save what wasn't there
    if "api_key" not in data:
        data["api_key"] = input("OpenWeatherMap API key: ")
        write_needed = True
    if "lat" not in data or overwrite_loc:
        data["lat"] = input("Latitude: ")
        write_needed = True
    if "lon" not in data or overwrite_loc:
        data["lon"] = input("Longitude: ")
        write_needed = True
    if "loc_name" not in data or overwrite_loc:
        data["loc_name"] = input("Nickname for location: ")
        write_needed = True

    if write_needed:
        with open(file_path, "w") as f:
            json.dump(data, f)

    # API call
    url = "https://api.openweathermap.org/data/2.5/weather?" + \
        f"lat={data["lat"]}&lon={data["lon"]}&appid={data["api_key"]}&units=metric"

    try:
        response = requests.get(url)

        if response.status_code == 200:
            weather = response.json()
            return (
                {
                    "temperature": int(round(weather["main"]["temp"])),
                    "feels_like": int(round(weather["main"]["feels_like"]))
                },
                data["loc_name"]
            )
        else:
            print('Error:', response.status_code)
            return None
    except requests.exceptions.RequestException as e:
        print('Error:', e)
        return None
