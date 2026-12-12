"""Окно системы геокодирования: выбор сервисов и показ результата."""

from __future__ import annotations

import os
import tkinter as tk
from tkinter import messagebox, ttk

from coordinate_format import format_coordinates
from geocoding import (
    GeocodingService,
    GoogleGeocoder,
    HereGeocoder,
    IGeocoder,
    OsmGeocoder,
    PhotonGeocoder,
    YandexGeocoder,
)
from logger import format_log
from logger_config import logger

YANDEX_API_KEY = os.getenv(
    "YANDEX_API_KEY",
    "94fcc272-ae95-4564-b93c-138aa2f103f9",
)
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
HERE_API_KEY = os.getenv("HERE_API_KEY", "")


class GeocodingApp:
    """Графическое окно поиска координат по адресу."""

    def __init__(self, root: tk.Tk) -> None:
        """Строит интерфейс.

        Args:
            root: корневое окно Tk.
        """
        self.root = root
        self.root.title("Система Геокодирования")
        self.root.geometry("540x460")
        self.setup_ui()

    def setup_ui(self) -> None:
        """Создаёт поля ввода, список сервисов и область результата."""
        frame_input = ttk.LabelFrame(self.root, text=" Ввод данных ")
        frame_input.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame_input, text="Адрес:").pack(anchor="w", padx=5, pady=2)
        self.entry_address = ttk.Entry(frame_input, width=60)
        self.entry_address.pack(fill="x", padx=5, pady=5)
        self.entry_address.insert(0, "Москва, Красная площадь, 1")

        frame_services = ttk.LabelFrame(
            self.root,
            text=" Выберите сервисы (порядок перебора) ",
        )
        frame_services.pack(fill="x", padx=10, pady=5)

        self.service_names = [
            "Yandex Maps API",
            "OpenStreetMap (Nominatim API)",
            "Komoot Photon API",
            "Google Maps API",
            "HERE Maps API",
        ]

        self.vars: dict[str, tk.BooleanVar] = {}
        for name in self.service_names:
            var = tk.BooleanVar(value=True)
            self.vars[name] = var
            checkbox = ttk.Checkbutton(frame_services, text=name, variable=var)
            checkbox.pack(anchor="w", padx=5, pady=2)

        button_search = ttk.Button(
            self.root,
            text="Найти координаты",
            command=self.on_search,
        )
        button_search.pack(pady=10)

        frame_result = ttk.LabelFrame(self.root, text=" Результат ")
        frame_result.pack(fill="both", expand=True, padx=10, pady=5)

        self.lbl_result = ttk.Label(
            frame_result,
            text="Координаты: -",
            font=("Arial", 10, "bold"),
        )
        self.lbl_result.pack(anchor="w", padx=5, pady=5)

        self.lbl_provider = ttk.Label(frame_result, text="Успешный сервис: -")
        self.lbl_provider.pack(anchor="w", padx=5, pady=2)

        ttk.Label(frame_result, text="Лог выполнения запросов:").pack(
            anchor="w",
            padx=5,
            pady=2,
        )
        self.txt_log = tk.Text(frame_result, height=8, state="disabled")
        self.txt_log.pack(fill="both", expand=True, padx=5, pady=5)

    def on_search(self) -> None:
        """Запускает поиск координат по выбранным сервисам."""
        address = self.entry_address.get().strip()
        if not address:
            logger.warning("Пустой адрес")
            messagebox.showwarning("Ошибка", "Введите адрес!")
            return

        available_geocoders = {
            "Yandex Maps API": YandexGeocoder(YANDEX_API_KEY),
            "OpenStreetMap (Nominatim API)": OsmGeocoder(),
            "Komoot Photon API": PhotonGeocoder(),
            "Google Maps API": GoogleGeocoder(GOOGLE_API_KEY),
            "HERE Maps API": HereGeocoder(HERE_API_KEY),
        }

        selected_geocoders: list[IGeocoder] = [
            available_geocoders[name]
            for name in self.service_names
            if self.vars[name].get()
        ]

        if not selected_geocoders:
            logger.warning("Не выбран ни один сервис")
            messagebox.showwarning("Ошибка", "Выберите хотя бы один сервис!")
            return

        logger.info("Пользователь запросил адрес «{}»", address)
        service = GeocodingService(selected_geocoders)
        coords, provider, logs = service.get_coordinates(address)

        self.txt_log.config(state="normal")
        self.txt_log.delete("1.0", tk.END)
        self.txt_log.insert(tk.END, format_log(f"Поиск адреса: {address}") + "\n")
        for line in logs:
            self.txt_log.insert(tk.END, format_log(line) + "\n")
        self.txt_log.config(state="disabled")

        if coords:
            text = format_coordinates(coords.latitude, coords.longitude)
            self.lbl_result.config(text="Координаты: " + text)
            self.lbl_provider.config(text=f"Успешный сервис: {provider}")
            logger.info("Показан результат от {}", provider)
        else:
            self.lbl_result.config(text="Координаты: Не найдены")
            self.lbl_provider.config(text="Успешный сервис: Ни один")
            logger.warning("Результат пользователю: координаты не найдены")


if __name__ == "__main__":
    logger.info("Запуск окна геокодирования")
    window = tk.Tk()
    GeocodingApp(window)
    window.mainloop()
