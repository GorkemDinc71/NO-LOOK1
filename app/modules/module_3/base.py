from abc import ABC, abstractmethod
from datetime import date

# Sefer durumları için izin verilen değerler
VALID_STATUSES = ("planned", "active", "completed", "cancelled")


# Sefer kurallarına aykırı işlemlerde fırlatılan istisna
class InvalidTripError(ValueError):
    pass


# Tüm sefer türlerinin ortak soyut taban sınıfı
class TripBase(ABC):
    # Sefer nesnesini oluşturur ve alanları setter ile doğrular
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, status="planned"):
        self._trip_id = trip_id
        self._vehicle_id = vehicle_id
        self._driver_name = None
        self._distance_km = None
        self._trip_date = None
        self._status = None
        self.driver_name = driver_name
        self.distance_km = distance_km
        self.trip_date = trip_date
        self.status = status

    # Sefer kimliği (salt okunur)
    @property
    def trip_id(self):
        return self._trip_id

    # Araç kimliği (salt okunur)
    @property
    def vehicle_id(self):
        return self._vehicle_id

    # Sürücü adı
    @property
    def driver_name(self):
        return self._driver_name

    # Sürücü adı boş olamaz
    @driver_name.setter
    def driver_name(self, value):
        if not isinstance(value, str) or not value.strip():
            raise InvalidTripError("Sürücü adı boş olamaz.")
        self._driver_name = value.strip()

    # Sefer mesafesi
    @property
    def distance_km(self):
        return self._distance_km

    # Mesafe pozitif bir sayı olmalı
    @distance_km.setter
    def distance_km(self, value):
        if not isinstance(value, (int, float)) or value <= 0:
            raise InvalidTripError("Mesafe sıfırdan büyük bir sayı olmalı.")
        self._distance_km = float(value)

    # Sefer tarihi
    @property
    def trip_date(self):
        return self._trip_date

    # Tarih date türünde olmalı
    @trip_date.setter
    def trip_date(self, value):
        if not isinstance(value, date):
            raise InvalidTripError("Sefer tarihi date türünde olmalı.")
        self._trip_date = value

    # Sefer durumu
    @property
    def status(self):
        return self._status

    # Durum izin verilen değerlerden biri olmalı
    @status.setter
    def status(self, value):
        if not self.is_valid_status(value):
            raise InvalidTripError(f"Geçersiz durum: {value}")
        self._status = value

    # Mesafeye göre batarya tüketimini yüzde olarak hesaplar
    @abstractmethod
    def calculate_battery_usage(self):
        pass

    # Sefer türünün adını döndürür
    @abstractmethod
    def get_trip_type(self):
        pass

    # Planlı seferi başlatır
    def start(self):
        if self._status != "planned":
            raise InvalidTripError("Sadece planlı sefer başlatılabilir.")
        self._status = "active"

    # Aktif seferi tamamlar
    def complete(self):
        if self._status != "active":
            raise InvalidTripError("Sadece aktif sefer tamamlanabilir.")
        self._status = "completed"

    # Tamamlanmamış seferi iptal eder
    def cancel(self):
        if self._status in ("completed", "cancelled"):
            raise InvalidTripError("Bu sefer iptal edilemez.")
        self._status = "cancelled"

    # Durum değerinin geçerli olup olmadığını kontrol eder
    @staticmethod
    def is_valid_status(value):
        return value in VALID_STATUSES

    # Mesafeyi okunaklı metne çevirir
    @staticmethod
    def format_distance(km):
        return f"{km:.1f} km"

    # İzin verilen durumları döndürür
    @classmethod
    def valid_statuses(cls):
        return VALID_STATUSES

    # Sözlükten sefer nesnesi üretir
    @classmethod
    def from_dict(cls, data):
        return cls(**data)

    # Sefer özetini metin olarak verir
    def __str__(self):
        return f"[{self.get_trip_type()}] #{self._trip_id} {self._driver_name} - {self.format_distance(self._distance_km)} ({self._status})"
