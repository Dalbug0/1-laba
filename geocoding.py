"""Сервисы геокодирования со слабой связностью через интерфейс IGeocoder."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from logger_config import logger


class Coordinates:
    """Пара географических координат."""

    def __init__(self, latitude: float, longitude: float) -> None:
        """Создаёт координаты.

        Args:
            latitude: широта.
            longitude: долгота.
        """
        self.latitude = latitude
        self.longitude = longitude

    def __repr__(self) -> str:
        """Возвращает строковое представление координат."""
        return f"{self.latitude}, {self.longitude}"


class IGeocoder(ABC):
    """Контракт сервиса геокодирования."""

    @abstractmethod
    def get_coordinates(self, address: str) -> Optional[Coordinates]:
        """Возвращает координаты адреса или None."""


def _http_get_json(url: str, timeout_seconds: int = 5) -> Optional[dict | list]:
    """Выполняет HTTPS GET и разбирает JSON.

    Args:
        url: адрес запроса, только https.
        timeout_seconds: таймаут сети.

    Returns:
        Разобранный JSON или None при ошибке сети/разбора.
    """
    if not url.startswith("https://"):
        logger.error("Отклонён небезопасный URL: {}", url[:32])
        return None

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "LabApp/1.0 Python"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:  # nosec B310
            payload = response.read().decode("utf-8")
            return json.loads(payload)
    except urllib.error.HTTPError as error:
        logger.warning("HTTP-ошибка {}: {}", error.code, error.reason)
    except urllib.error.URLError as error:
        logger.warning("Сетевая ошибка: {}", error.reason)
    except TimeoutError as error:
        logger.warning("Таймаут запроса: {}", error)
    except json.JSONDecodeError as error:
        logger.warning("Некорректный JSON: {}", error)
    except OSError as error:
        logger.warning("Ошибка ввода-вывода при запросе: {}", error)
    return None


class OsmGeocoder(IGeocoder):
    """Геокодирование через OpenStreetMap Nominatim."""

    def get_coordinates(self, address: str) -> Optional[Coordinates]:
        """Запрашивает координаты адреса в OpenStreetMap."""
        logger.info("Запрос к OpenStreetMap")
        query = urllib.parse.quote(address)
        url = (
            "https://nominatim.openstreetmap.org/search"
            f"?format=json&q={query}"
        )
        data = _http_get_json(url)
        if not isinstance(data, list) or not data:
            logger.debug("OpenStreetMap не вернул результат")
            return None
        try:
            latitude = float(data[0]["lat"])
            longitude = float(data[0]["lon"])
        except (KeyError, TypeError, ValueError) as error:
            logger.warning("Не удалось разобрать ответ OpenStreetMap: {}", error)
            return None
        logger.debug("OpenStreetMap: {}, {}", latitude, longitude)
        return Coordinates(latitude, longitude)


class PhotonGeocoder(IGeocoder):
    """Геокодирование через Komoot Photon."""

    def get_coordinates(self, address: str) -> Optional[Coordinates]:
        """Запрашивает координаты адреса в Photon."""
        logger.info("Запрос к Photon")
        query = urllib.parse.quote(address)
        url = f"https://photon.komoot.io/api/?q={query}"
        data = _http_get_json(url)
        if not isinstance(data, dict):
            logger.debug("Photon не вернул результат")
            return None
        features = data.get("features", [])
        if not features:
            logger.debug("Photon: пустой список features")
            return None
        try:
            pair = features[0]["geometry"]["coordinates"]
            longitude = float(pair[0])
            latitude = float(pair[1])
        except (KeyError, TypeError, ValueError, IndexError) as error:
            logger.warning("Не удалось разобрать ответ Photon: {}", error)
            return None
        logger.debug("Photon: {}, {}", latitude, longitude)
        return Coordinates(latitude, longitude)


class YandexGeocoder(IGeocoder):
    """Геокодирование через Яндекс Карты."""

    def __init__(self, api_key: str) -> None:
        """Сохраняет ключ API Яндекса.

        Args:
            api_key: ключ доступа; пустой ключ отключает сервис.
        """
        self._api_key = api_key

    def get_coordinates(self, address: str) -> Optional[Coordinates]:
        """Запрашивает координаты адреса в Яндекс Картах."""
        if not self._api_key:
            logger.warning("Ключ Яндекс Карты не задан, сервис пропущен")
            return None
        logger.info("Запрос к Яндекс Карты")
        query = urllib.parse.quote(address)
        url = (
            "https://geocode-maps.yandex.ru/v1/"
            f"?apikey={urllib.parse.quote(self._api_key)}"
            f"&geocode={query}&lang=ru_RU&format=json"
        )
        data = _http_get_json(url)
        if not isinstance(data, dict):
            logger.debug("Яндекс Карты не вернули результат")
            return None
        try:
            members = data["response"]["GeoObjectCollection"]["featureMember"]
            if not members:
                return None
            pos = members[0]["GeoObject"]["Point"]["pos"].split()
            longitude = float(pos[0])
            latitude = float(pos[1])
        except (KeyError, TypeError, ValueError, IndexError) as error:
            logger.warning("Не удалось разобрать ответ Яндекс Карты: {}", error)
            return None
        logger.debug("Яндекс Карты: {}, {}", latitude, longitude)
        return Coordinates(latitude, longitude)


class GoogleGeocoder(IGeocoder):
    """Геокодирование через Google Maps."""

    def __init__(self, api_key: str = "") -> None:
        """Сохраняет ключ API Google.

        Args:
            api_key: ключ доступа; пустой ключ отключает сервис.
        """
        self._api_key = api_key

    def get_coordinates(self, address: str) -> Optional[Coordinates]:
        """Запрашивает координаты адреса в Google Maps."""
        if not self._api_key:
            logger.warning("Ключ Google Maps не задан, сервис пропущен")
            return None
        logger.info("Запрос к Google Maps")
        query = urllib.parse.quote(address)
        key = urllib.parse.quote(self._api_key)
        url = (
            "https://maps.googleapis.com/maps/api/geocode/json"
            f"?address={query}&key={key}"
        )
        data = _http_get_json(url)
        if not isinstance(data, dict):
            logger.debug("Google Maps не вернул результат")
            return None
        try:
            if data.get("status") != "OK" or not data.get("results"):
                return None
            location = data["results"][0]["geometry"]["location"]
            latitude = float(location["lat"])
            longitude = float(location["lng"])
        except (KeyError, TypeError, ValueError, IndexError) as error:
            logger.warning("Не удалось разобрать ответ Google Maps: {}", error)
            return None
        logger.debug("Google Maps: {}, {}", latitude, longitude)
        return Coordinates(latitude, longitude)


class HereGeocoder(IGeocoder):
    """Геокодирование через HERE Maps."""

    def __init__(self, api_key: str = "") -> None:
        """Сохраняет ключ API HERE.

        Args:
            api_key: ключ доступа; пустой ключ отключает сервис.
        """
        self._api_key = api_key

    def get_coordinates(self, address: str) -> Optional[Coordinates]:
        """Запрашивает координаты адреса в HERE Maps."""
        if not self._api_key:
            logger.warning("Ключ HERE не задан, сервис пропущен")
            return None
        logger.info("Запрос к HERE")
        query = urllib.parse.quote(address)
        key = urllib.parse.quote(self._api_key)
        url = (
            "https://geocode.search.hereapi.com/v1/geocode"
            f"?q={query}&apiKey={key}"
        )
        data = _http_get_json(url)
        if not isinstance(data, dict):
            logger.debug("HERE не вернул результат")
            return None
        try:
            items = data.get("items", [])
            if not items:
                return None
            position = items[0]["position"]
            latitude = float(position["lat"])
            longitude = float(position["lng"])
        except (KeyError, TypeError, ValueError, IndexError) as error:
            logger.warning("Не удалось разобрать ответ HERE: {}", error)
            return None
        logger.debug("HERE: {}, {}", latitude, longitude)
        return Coordinates(latitude, longitude)


class GeocodingService:
    """Основной модуль: опрашивает сервисы до первого успеха."""

    def __init__(self, geocoders: List[IGeocoder]) -> None:
        """Принимает список реализаций IGeocoder.

        Args:
            geocoders: порядок перебора сервисов.
        """
        self._geocoders = geocoders

    def get_coordinates(
        self,
        address: str,
    ) -> Tuple[Optional[Coordinates], Optional[str], list[str]]:
        """Ищет координаты адреса через внедрённые сервисы.

        Args:
            address: текстовый адрес.

        Returns:
            Кортеж (координаты, имя сервиса, журнал попыток).
        """
        logs: list[str] = []
        logger.info("Поиск координат для адреса «{}»", address)
        for geocoder in self._geocoders:
            provider_name = geocoder.__class__.__name__
            logs.append(f"Запрос к API ({provider_name})...")
            coords = geocoder.get_coordinates(address)
            if coords is not None:
                message = f"Успешно получено от {provider_name}: {coords}"
                logs.append(message)
                logger.info(message)
                return coords, provider_name, logs
            logs.append(
                f"{provider_name} не смог найти координаты или вернул ошибку."
            )

        logs.append("Ни один из выбранных сервисов не вернул результат.")
        logger.warning("Координаты не найдены ни одним сервисом")
        return None, None, logs
