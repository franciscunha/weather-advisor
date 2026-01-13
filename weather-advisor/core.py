from sys import argv
from os import path
from weather_api import fetch_current_weather
from weather_data import WeatherData
from console import ConsoleApp


def main() -> None:
    overwrite_loc = False

    data_path = path.join(path.dirname(__file__), "../data/weather.csv")
    api_path = path.join(path.dirname(__file__), "../data/api.json")

    if len(argv) == 3:
        data_path = argv[1]
        api_path = argv[2]
    else:
        print("No paths were specified, using defaults:")
        print(f"Data path {data_path}")
        print(f"API data path {api_path}")
        print(
            "To specify paths, call: weather-advisor [data_path] [api_data_path]")

    while True:
        res = fetch_current_weather(api_path, overwrite_loc)
        if res is None:
            print("Error fetching weather")
            return

        overwrite_loc = False
        current_weather, location = res

        data = WeatherData(data_path)
        data.load()

        app = ConsoleApp(current_weather, data, location)
        quit = app.run()

        data.save()

        if quit:
            return
        else:
            overwrite_loc = True


if __name__ == "__main__":
    main()
