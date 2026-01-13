from pathlib import Path
from typing import TypedDict, Union
import pandas as pd


class Weather(TypedDict, total=True):
    feels_like: int
    temperature: int


class Entry(TypedDict, total=True):
    weather: Weather
    comfort: int
    clothes: list[str]


class WeatherData:
    _FEELS_LIKE = "Feels like"
    _TEMPERATURE = "Temperature"
    _COMFORT = "Comfort"

    def __init__(self, file_path: Union[Path, str]):
        self.file_path = Path(file_path)
        self.all_clothing: set[str] = set()

    def __enter__(self):
        self.load()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):  # type: ignore
        self.save()

    def load(self):
        self._entries: list[Entry] = []
        df = pd.read_csv(self.file_path)  # type: ignore

        self.all_clothing = set(df.columns.tolist()) - \
            set([self._TEMPERATURE, self._FEELS_LIKE, self._COMFORT])

        for _i, row in df.iterrows():
            self._entries.append({
                "weather": {
                    "temperature": int(row[self._TEMPERATURE]),
                    "feels_like": int(row[self._FEELS_LIKE])
                },
                "comfort": int(row[self._COMFORT]),
                "clothes": [
                    clothing for clothing in self.all_clothing
                    if row[clothing] == 1
                ]
            })

    def save(self):
        df = pd.DataFrame(columns=(
            [
                self._TEMPERATURE,
                self._FEELS_LIKE,
                self._COMFORT
            ].extend(self.all_clothing))
        )
        for entry in self._entries:
            row = {
                self._TEMPERATURE: entry["weather"]["temperature"],
                self._FEELS_LIKE: entry["weather"]["feels_like"],
                self._COMFORT: entry["comfort"],
            }

            for clothing in entry["clothes"]:
                row[clothing] = 1

            clothes_not_in_entry = \
                self.all_clothing.difference(entry["clothes"])
            for clothing in clothes_not_in_entry:
                row[clothing] = 0

            df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)

        df.to_csv(self.file_path, index=False)

    def new_entry(self, entry: Entry):
        self.all_clothing.update(entry["clothes"])
        self._entries.append(entry)

    def get_entries_sorted_by_similarity(self, weather: Weather) -> list[Entry]:
        def sort_key(x: Entry) -> float:
            return abs(x["weather"]["temperature"] - weather["temperature"]) \
                + (2 * abs(x["weather"]["feels_like"] - weather["feels_like"]))
        return sorted(self._entries, key=sort_key)
