import os
from weather_data import Entry, Weather, WeatherData


def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def print_current_weather(current_weather: Weather) -> None:
    print(
        f"Current temperature: {current_weather['temperature']}°" +
        " | " +
        f"Feels like: {current_weather['feels_like']}°"
    )


def print_entry(entry: Entry, highlight: bool = False) -> None:
    effect_reset = "\033[0m"
    highlight_open = "" if highlight else "\033[2m"
    comfort_color_open = ""
    if entry["comfort"] < 0:
        comfort_color_open = "\033[36m"
    if entry["comfort"] > 0:
        comfort_color_open = "\033[33m"

    temperature_whitespace = ""
    if abs(entry['weather']['temperature']) < 10:
        temperature_whitespace += " "
    if entry['weather']['temperature'] > 0:
        temperature_whitespace += " "

    feels_like_whitespace = ""
    if abs(entry['weather']['feels_like']) < 10:
        feels_like_whitespace += " "
    if entry['weather']['feels_like'] > 0:
        feels_like_whitespace += " "

    print(
        highlight_open +
        f"{temperature_whitespace}{entry['weather']['temperature']}°" +
        f" (fl {feels_like_whitespace}{entry['weather']['feels_like']}°)" +
        "\t| " +
        comfort_color_open + f"Comfort: {entry['comfort']}" + effect_reset + highlight_open +
        "\t| " +
        f"Wearing: " + ", ".join(entry["clothes"]) +
        effect_reset
    )


def print_entries(entries: list[Entry]) -> None:
    print("In similar weather, you've worn:")
    for i, entry in enumerate(entries):
        print_entry(entry, i < 5)


def print_instructions() -> None:
    print("\033[3mpress enter to register a new entry\033[0m")


def read_new_entry() -> None:
    pass


def main_screen(data: WeatherData, current_weather: Weather) -> None:
    print_instructions()
    print()
    print_current_weather(current_weather)
    print()
    print_entries(data.get_entries_sorted_by_similarity(current_weather))


def run():
    # TODO dont hardcode this
    data = WeatherData("../data/weather.csv")
    current_weather: Weather = {"feels_like": 4, "temperature": 8}

    while True:
        clear()

        main_screen(data, current_weather)

        cmd = input()
        if cmd == "q" or cmd == "quit":
            break

        read_new_entry()


if __name__ == "__main__":
    run()
