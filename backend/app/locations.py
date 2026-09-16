"""
Centralized location registry for the Gaza Strip.

This is the ONLY place the governorate -> city/area hierarchy is defined.
The API exposes it via GET /api/locations so the frontend never hardcodes
or duplicates this list; both the citizen-facing dropdowns and server-side
validation read from this same source.

These are real governorates and localities of the Gaza Strip, not
placeholder/fictional names.
"""
from typing import Dict, List, TypedDict


class City(TypedDict):
    id: str
    name: str


class Governorate(TypedDict):
    id: str
    name: str
    cities: List[City]


GOVERNORATES: List[Governorate] = [
    {
        "id": "north_gaza",
        "name": "North Gaza",
        "cities": [
            {"id": "beit_hanoun", "name": "Beit Hanoun"},
            {"id": "beit_lahia", "name": "Beit Lahia"},
            {"id": "jabalia", "name": "Jabalia"},
            {"id": "umm_al_nasr", "name": "Umm al-Nasr"},
        ],
    },
    {
        "id": "gaza",
        "name": "Gaza",
        "cities": [
            {"id": "gaza_city", "name": "Gaza City"},
            {"id": "zeitoun", "name": "Zeitoun"},
            {"id": "sheikh_radwan", "name": "Sheikh Radwan"},
            {"id": "tuffah", "name": "Tuffah"},
            {"id": "shujaiyya", "name": "Shuja'iyya"},
        ],
    },
    {
        "id": "deir_al_balah",
        "name": "Deir al-Balah",
        "cities": [
            {"id": "deir_al_balah_city", "name": "Deir al-Balah City"},
            {"id": "al_zawayda", "name": "Al-Zawayda"},
            {"id": "al_nuseirat", "name": "Al-Nuseirat"},
            {"id": "al_bureij", "name": "Al-Bureij"},
            {"id": "al_maghazi", "name": "Al-Maghazi"},
        ],
    },
    {
        "id": "khan_younis",
        "name": "Khan Younis",
        "cities": [
            {"id": "khan_younis_city", "name": "Khan Younis City"},
            {"id": "abasan", "name": "Abasan"},
            {"id": "bani_suheila", "name": "Bani Suheila"},
            {"id": "al_qarara", "name": "Al-Qarara"},
        ],
    },
    {
        "id": "rafah",
        "name": "Rafah",
        "cities": [
            {"id": "rafah_city", "name": "Rafah City"},
            {"id": "tel_al_sultan", "name": "Tel al-Sultan"},
            {"id": "shaboura", "name": "Shaboura"},
        ],
    },
]

_GOVERNORATE_IDS = {g["id"] for g in GOVERNORATES}
_CITIES_BY_GOVERNORATE: Dict[str, set] = {g["id"]: {c["id"] for c in g["cities"]} for g in GOVERNORATES}
_NAME_LOOKUP: Dict[str, str] = {g["id"]: g["name"] for g in GOVERNORATES}
for _g in GOVERNORATES:
    for _c in _g["cities"]:
        _NAME_LOOKUP[_c["id"]] = _c["name"]


def is_valid_governorate(governorate_id: str) -> bool:
    return governorate_id in _GOVERNORATE_IDS


def is_valid_city_for_governorate(governorate_id: str, city_id: str) -> bool:
    return city_id in _CITIES_BY_GOVERNORATE.get(governorate_id, set())


def display_name(location_id: str) -> str:
    """Best-effort human-readable name for a governorate or city id."""
    return _NAME_LOOKUP.get(location_id, location_id)
