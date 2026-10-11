import json
import urllib.parse
import urllib.request
from abc import ABC, abstractmethod
from typing import List, Optional


class Coordinates:
    def __init__(self, latitude: float, longitude: float):
        self.latitude = latitude
        self.longitude = longitude

    def __repr__(self):
        return f"{self.latitude}, {self.longitude}"


class IGeocoder(ABC):
    @abstractmethod
    def get_coordinates(self, address: str) -> Optional[Coordinates]:
        pass


class OsmGeocoder(IGeocoder):
    def get_coordinates(self, address: str) -> Optional[Coordinates]:
        try:
            url = f"https://nominatim.openstreetmap.org/search?format=json&q={urllib.parse.quote(address)}"
            req = urllib.request.Request(url, headers={"User-Agent": "LabApp/1.0 Python"})
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                if data and len(data) > 0:
                    return Coordinates(float(data[0]["lat"]), float(data[0]["lon"]))
        except Exception:
            pass
        return None


class PhotonGeocoder(IGeocoder):
    def get_coordinates(self, address: str) -> Optional[Coordinates]:
        try:
            url = f"https://photon.komoot.io/api/?q={urllib.parse.quote(address)}"
            req = urllib.request.Request(url, headers={"User-Agent": "LabApp/1.0 Python"})
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                features = data.get("features", [])
                if features:
                    coords = features[0]["geometry"]["coordinates"]
                    return Coordinates(coords[1], coords[0])
        except Exception:
            pass
        return None


class YandexGeocoder(IGeocoder):
    def __init__(self, api_key: str):
        self._api_key = api_key

    def get_coordinates(self, address: str) -> Optional[Coordinates]:
        if not self._api_key:
            return None
        url = (
            "https://geocode-maps.yandex.ru/v1/"
            f"?apikey={self._api_key}"
            f"&geocode={urllib.parse.quote(address)}"
            "&lang=ru_RU"
            "&format=json"
        )
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "LabApp/1.0 Python"})
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                members = data["response"]["GeoObjectCollection"]["featureMember"]
                if members:
                    pos = members[0]["GeoObject"]["Point"]["pos"].split()
                    return Coordinates(float(pos[1]), float(pos[0]))
        except Exception:
            pass
        return None


class GoogleGeocoder(IGeocoder):
    def __init__(self, api_key: str = ""):
        self._api_key = api_key

    def get_coordinates(self, address: str) -> Optional[Coordinates]:
        if not self._api_key:
            return None
        try:
            url = f"https://maps.googleapis.com/maps/api/geocode/json?address={urllib.parse.quote(address)}&key={self._api_key}"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                if data.get("status") == "OK" and data.get("results"):
                    loc = data["results"][0]["geometry"]["location"]
                    return Coordinates(loc["lat"], loc["lng"])
        except Exception:
            pass
        return None


class HereGeocoder(IGeocoder):
    def __init__(self, api_key: str = ""):
        self._api_key = api_key

    def get_coordinates(self, address: str) -> Optional[Coordinates]:
        if not self._api_key:
            return None
        try:
            url = f"https://geocode.search.hereapi.com/v1/geocode?q={urllib.parse.quote(address)}&apiKey={self._api_key}"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                items = data.get("items", [])
                if items:
                    pos = items[0]["position"]
                    return Coordinates(pos["lat"], pos["lng"])
        except Exception:
            pass
        return None


class GeocodingService:
    def __init__(self, geocoders: List[IGeocoder]):
        self._geocoders = geocoders

    def get_coordinates(self, address: str) -> tuple[Optional[Coordinates], Optional[str], list[str]]:
        logs = []
        for geocoder in self._geocoders:
            provider_name = geocoder.__class__.__name__
            logs.append(f"Запрос к API ({provider_name})...")
            coords = geocoder.get_coordinates(address)
            if coords is not None:
                logs.append(f"Успешно получено от {provider_name}: {coords}")
                return coords, provider_name, logs
            logs.append(f"{provider_name} не смог найти координаты или вернул ошибку.")

        logs.append("Ни один из выбранных сервисов не вернул результат.")
        return None, None, logs