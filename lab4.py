import time
import uuid
from enum import Enum
from dataclasses import dataclass
from datetime import datetime
from abc import ABC, abstractmethod

# ==========================================
# 1. ПЕРЕЛІЧУВАНИЙ ТИП (Enum)
# ==========================================
class PrecipitationType(Enum):
    RAIN = "Дощ 🌧️"
    SNOW = "Сніг ❄️"
    CLEAR = "Ясно ☀️"

# ==========================================
# 2. СТРУКТУРА ДАНИХ (Dataclass + Магічні методи)
# ==========================================
@dataclass
class WeatherRecord:
    date: datetime
    temperature: float
    precipitation: PrecipitationType

    # --- 1. Магічні методи представлення об'єкта ---
    def __str__(self):
        """Зрозумілий вивід для користувача (print)"""
        return f"Погода на {self.date.strftime('%d.%m.%Y')}: {self.temperature}°C, {self.precipitation.value}"

    def __repr__(self):
        """Технічний вивід для розробника (вивід у списках)"""
        return f"WeatherRecord(date='{self.date.strftime('%Y-%m-%d')}', temp={self.temperature}, precip='{self.precipitation.name}')"

    # --- 2. Математика бізнесу (перевантаження додавання) ---
    def __add__(self, other):
        if isinstance(other, (int, float)):
            # Калібрування температури: якщо датчик дав збій, ми додаємо поправку (+/- градуси).
            # ВАЖЛИВО: Повертаємо АБСОЛЮТНО НОВИЙ об'єкт, щоб не зламати старі дані!
            return WeatherRecord(self.date, self.temperature + other, self.precipitation)
        elif isinstance(other, WeatherRecord):
            # Додавання двох записів дає сумарну температуру (наприклад, для розрахунку градусо-днів)
            return self.temperature + other.temperature
        raise TypeError("Додавати можна лише число (для калібрування) або інший метеозапис!")

# ==========================================
# 3. БАЗОВИЙ АБСТРАКТНИЙ КЛАС ТА НАЩАДКИ
# ==========================================
class Report(ABC):
    def __init__(self, title: str, records: list[WeatherRecord]):
        self._id = str(uuid.uuid4())[:8]
        self.title = title
        self.records = records

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str):
        if len(value.strip()) < 3:
            raise ValueError("Назва звіту має містити хоча б 3 символи!")
        self._title = value

    @abstractmethod
    def generate_info(self) -> str:
        pass

class DailyForecast(Report):
    def __init__(self, title: str, records: list[WeatherRecord], confidence: int):
        super().__init__(title, records)
        self.confidence = confidence

    @property
    def confidence(self) -> int:
        return self._confidence

    @confidence.setter
    def confidence(self, value: int):
        if not (0 <= value <= 100):
            raise ValueError("Рівень впевненості має бути від 0 до 100%!")
        self._confidence = value

    def generate_info(self) -> str:
        if not self.records: return "Немає даних"
        return f"[ПРОГНОЗ | Впевненість {self.confidence}%] {self.title} -> {self.records[-1].temperature}°C"

class MonthlyReport(Report):
    def __init__(self, title: str, records: list[WeatherRecord], month_name: str):
        super().__init__(title, records)
        self.month_name = month_name

    def generate_info(self) -> str:
        if not self.records: return "Немає даних"
        avg_temp = sum(r.temperature for r in self.records) / len(self.records)
        return f"[МІСЯЧНИЙ ЗВІТ | {self.month_name.upper()}] {self.title} -> Середня темп: {avg_temp:.2f}°C"

# ==========================================
# 4. КЛАС-МЕНЕДЖЕР (Композиція + Ітератор)
# ==========================================
class MeteoStation:
    def __init__(self, name: str):
        self.name = name
        self._reports: list[Report] = []

    def add_report(self, report: Report):
        self._reports.append(report)

    # --- 3. Обмеження ітерації (Сортування) ---
    def __iter__(self):
        # Замість звичайного виводу, сортуємо звіти від найменшого (мало записів) до найбільшого
        sorted_reports = sorted(self._reports, key=lambda r: len(r.records))
        return iter(sorted_reports)

# ==========================================
# 5. КОНТЕКСТНИЙ МЕНЕДЖЕР (Сценарій Time-Out)
# ==========================================
class SatelliteConnection:
    def __init__(self, station: MeteoStation, timeout_seconds: int):
        self.station = station
        self.timeout_seconds = timeout_seconds
        self.status = "Pending"
        self.start_time = 0.0

    def __enter__(self):
        print(f"\n-> [ENTER] Початок підключення до супутника для станції '{self.station.name}'...")
        self.start_time = time.time()
        self.status = "Active"
        return self

    def __exit__(self, exc_type, exc_val, traceback):
        elapsed_time = time.time() - self.start_time
        
        # Перевірка на Time-Out (якщо процес зайняв надто багато часу)
        if elapsed_time > self.timeout_seconds:
            self.status = "Expired"
            print(f"<- [EXIT] Час вийшов ({elapsed_time:.1f} сек). Зв'язок розірвано. Статус: {self.status}.")
        else:
            self.status = "Completed"
            print(f"<- [EXIT] Дані успішно завантажено ({elapsed_time:.1f} сек). Статус: {self.status}.")
        
        if exc_type:
            print(f"   [!] Увага, під час сесії виникла помилка: {exc_val}")
        return False  # Дозволяємо помилкам спливати далі, якщо вони були

# ==========================================
# БЛОК ДЕМОНСТРАЦІЇ
# ==========================================
if __name__ == "__main__":
    print("=== Демонстрація Лабораторної №4 (Метеоаналізатор) ===\n")

    # Створюємо тестові дані
    rec1 = WeatherRecord(datetime(2026, 5, 10), 22.5, PrecipitationType.CLEAR)
    rec2 = WeatherRecord(datetime(2026, 5, 11), 18.0, PrecipitationType.RAIN)
    rec3 = WeatherRecord(datetime(2026, 12, 1), -5.0, PrecipitationType.SNOW)

    # 1. Демонстрація __str__ та __repr__
    print("--- Демонстрація __str__ та __repr__ ---")
    print(rec1)          # Красиво для користувача (__str__)
    print([rec1])        # Технічно для списків (__repr__)

    # 2. Демонстрація 'Математики бізнесу' (__add__)
    print("\n--- Демонстрація 'Математики бізнесу' (__add__) ---")
    calibrated_rec = rec1 + 2.5  # Калібруємо температуру на +2.5 градуси
    print(f"До калібрування: {rec1.temperature}°C | Після поправки (+2.5): {calibrated_rec.temperature}°C")
    
    sum_temp = rec1 + rec2       # Сумуємо два записи
    print(f"Сумарна температура за два дні: {sum_temp}°C")

    # Ініціалізація системи та додавання звітів В ХАОТИЧНОМУ ПОРЯДКУ
    station = MeteoStation("Вінниця-Центр")
    report_long = MonthlyReport("Детальний зимовий", [rec1, rec2, rec3], month_name="Грудень") # 3 записи
    report_short = DailyForecast("Короткий прогноз", [rec1], confidence=90)                    # 1 запис
    report_mid = DailyForecast("Середній прогноз", [rec1, rec2], confidence=80)                # 2 записи

    station.add_report(report_long)
    station.add_report(report_short)
    station.add_report(report_mid)

    # 3. Демонстрація обмеження ітерації (__iter__)
    print("\n--- Демонстрація обмеження ітерації (Сортування за об'ємом даних) ---")
    # Виведе від 1 запису (short) до 3 записів (long), незважаючи на те, що ми додавали long першим!
    for idx, report in enumerate(station, 1):
        print(f"{idx}. Звіт '{report.title}' містить записів: {len(report.records)}")

    # 4. Демонстрація Контекстного менеджера (Time-Out сценарій)
    print("\n--- Демонстрація Контекстного менеджера (Time-Out сценарій) ---")
    
    # Сценарій 1: Успішна швидка сесія
    with SatelliteConnection(station, timeout_seconds=2) as session:
        time.sleep(0.5) # Швидка передача даних
        print("   [Система] Завантаження пакету метеоданих №1...")

    # Сценарій 2: Сесія з Time-Out (Затримка сигналу)
    with SatelliteConnection(station, timeout_seconds=2) as session:
        time.sleep(3) # Імітація довгої затримки сигналу супутника (понад 2 секунди)
        print("   [Система] Завантаження пакету метеоданих №2...")