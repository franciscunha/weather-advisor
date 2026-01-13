from pathlib import Path
from typing import TypedDict, Union
import pandas as pd


class WeatherEntry(TypedDict, total=True):
    feels_like: int
    temperature: int
    comfort: int
    clothes: list[str]


class WeatherData:
    _FEELS_LIKE = "Feels like"
    _TEMPERATURE = "Temperature"
    _COMFORT = "Comfort"

    def __init__(self, file_path: Union[Path, str]):
        self.file_path = Path(file_path)
        self._all_clothing: set[str] = set()

    def load(self):
        self._entries: list[WeatherEntry] = []
        df = pd.read_csv(self.file_path)  # type: ignore

        self._all_clothing = set(df.columns.tolist()) - \
            set([self._TEMPERATURE, self._FEELS_LIKE, self._COMFORT])

        for _i, row in df.iterrows():
            self._entries.append({
                "temperature": int(row[self._TEMPERATURE]),
                "feels_like": int(row[self._FEELS_LIKE]),
                "comfort": int(row[self._COMFORT]),
                "clothes": [
                    clothing for clothing in self._all_clothing
                    if row[clothing] == 1
                ]
            })

    def save(self):
        df = pd.DataFrame(columns=(
            [
                self._TEMPERATURE,
                self._FEELS_LIKE,
                self._COMFORT
            ].extend(self._all_clothing))
        )
        for entry in self._entries:
            row = {
                self._TEMPERATURE: entry["temperature"],
                self._FEELS_LIKE: entry["feels_like"],
                self._COMFORT: entry["comfort"],
            }

            for clothing in entry["clothes"]:
                row[clothing] = 1

            clothes_not_in_entry = \
                self._all_clothing.difference(entry["clothes"])
            for clothing in clothes_not_in_entry:
                row[clothing] = 0

            df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)

        df.to_csv(self.file_path, index=False)

    def new_entry(self, entry: WeatherEntry):
        self._all_clothing.update(entry["clothes"])
        self._entries.append(entry)

    def get_entries_sorted_by_similarity(
        self,
        temperature: int,
        feels_like: int
    ) -> list[WeatherEntry]:
        def sort_key(x: WeatherEntry) -> float:
            return abs(x["temperature"] - temperature) + (2 * abs(x["feels_like"] - feels_like))
        return sorted(self._entries, key=sort_key)
