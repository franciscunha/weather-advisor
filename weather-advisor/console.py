import os
from weather_data import Entry, Weather, WeatherData


class ConsoleApp:
    def __init__(
        self,
        current_weather: Weather,
        data: WeatherData,
        location_nickname: str
    ) -> None:
        self.current_weather = current_weather
        self.data = data
        self.location = location_nickname

    def _clear(self) -> None:
        os.system("cls" if os.name == "nt" else "clear")

    def _print_current_weather(self) -> None:
        print(
            f"Current temperature: {self.current_weather['temperature']}°" +
            " | " +
            f"Feels like: {self.current_weather['feels_like']}°" +
            " | " +
            f"Location: {self.location}"
        )

    def _print_entry(self, entry: Entry, highlight: bool = False) -> None:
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

    def _print_entries(self, entries: list[Entry]) -> None:
        print("In similar weather, you've worn:")
        for i, entry in enumerate(entries):
            self._print_entry(entry, i < 5)

    def _print_instructions(self) -> None:
        print(
            "\033[3mpress enter to register a new entry, l to set new location, or q to quit\033[0m")

    def _read_new_clothing(self) -> str | None:
        name = None

        while True:
            self._clear()
            name = input("What do you call the item of clothing? ")

            print()
            print(f"New item of clothing: {name}")
            print()
            print("\033[1mc\033[0m to cancel")
            print("\033[1me\033[0m to edit")
            print("\033[1my\033[0m to confirm")

            cmd = input()

            if cmd == "c":
                return None

            if cmd == "y":
                return name

            if cmd == "e":
                continue

    def _read_new_entry(self) -> Entry | None:
        comfort: int | None = None
        selected_clothes: set[int] = set()
        available_clothes = list(self.data.all_clothing)

        while True:
            self._clear()

            self._print_current_weather()
            print()

            if comfort is None:
                try:
                    comfort = int(
                        input("What was your comfort level (from -5 to 5)? "))
                except ValueError:
                    continue
            else:
                print(f"Comfort level: {comfort}")

            print()
            print("What clothes were you wearing?")

            for i, clothing_option in enumerate(available_clothes):
                selection = "[x]" if i in selected_clothes else "[ ]"
                print(f"{i:02} - {selection} {clothing_option}")

            print("\033[1mn\033[0m to add a new type of clothing")
            print("\033[1mc\033[0m to cancel")
            print("\033[1my\033[0m to finish selection")

            cmd = input()

            if cmd == "c":
                return None

            if cmd == "y":
                # Go on to build entry
                break

            if cmd == "n":
                new_clothing = self._read_new_clothing()
                if new_clothing is not None and new_clothing not in available_clothes:
                    available_clothes.append(new_clothing)
                    selected_clothes.add(len(available_clothes) - 1)
                continue

            try:
                selected_index = int(cmd)
                if selected_index >= len(available_clothes) or selected_index < 0:
                    continue

                if selected_index in selected_clothes:
                    selected_clothes.remove(selected_index)
                else:
                    selected_clothes.add(selected_index)
            except ValueError:
                continue

        return {
            "weather": self.current_weather,
            "comfort": comfort,
            "clothes": [available_clothes[i] for i in selected_clothes]
        }

    def _main_screen(self) -> None:
        self._print_instructions()
        print()
        self._print_current_weather()
        print()
        self._print_entries(
            self.data.get_entries_sorted_by_similarity(self.current_weather)
        )

    def run(self) -> None:

        # TODO also not hardcode this
        with WeatherData("../data/weather.csv") as data:
            while True:
                self._clear()

                self._main_screen()

                cmd = input()
                # TODO "l" to set new location
                if cmd == "q" or cmd == "quit":
                    break

                new_entry = self._read_new_entry()
                if new_entry is not None:
                    data.new_entry(new_entry)
