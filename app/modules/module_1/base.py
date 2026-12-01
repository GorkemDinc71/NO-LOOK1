from abc import ABC, abstractmethod
from enum import Enum


# Araç durumlarını tanımlar
class VehicleStatus(Enum):
    AVAILABLE = "available"
    ON_TRIP = "on_trip"
    CHARGING = "charging"
    MAINTENANCE = "maintenance"


# Tüm araç türlerinin ortak soyut taban sınıfı
class VehicleBase(ABC):
    _created_count = 0

    def __init__(self, vehicle_id, plate, model, battery_capacity_kwh, battery_level, consumption_kwh_per_km, status=VehicleStatus.AVAILABLE):
        self._vehicle_id = vehicle_id
        self._model = model
        self.plate = plate
        self.battery_capacity_kwh = battery_capacity_kwh
        self.battery_level = battery_level
        self.consumption_kwh_per_km = consumption_kwh_per_km
        self.status = status
        VehicleBase._created_count += 1

    # Araç kimliği sadece okunabilir
    @property
    def vehicle_id(self):
        return self._vehicle_id

    # Araç modeli sadece okunabilir
    @property
    def model(self):
        return self._model

    @property
    def plate(self):
        return self._plate

    # Plaka boş olamaz, büyük harfe çevrilir
    @plate.setter
    def plate(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Plaka boş olmayan bir metin olmalıdır.")
        self._plate = value.strip().upper()

    @property
    def battery_capacity_kwh(self):
        return self._battery_capacity_kwh

    # Batarya kapasitesi pozitif olmalıdır
    @battery_capacity_kwh.setter
    def battery_capacity_kwh(self, value):
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValueError("Batarya kapasitesi 0'dan büyük bir sayı olmalıdır.")
        self._battery_capacity_kwh = value

    @property
    def battery_level(self):
        return self._battery_level

    # Batarya seviyesi 0-100 arasında olmalıdır
    @battery_level.setter
    def battery_level(self, value):
        if not VehicleBase.is_valid_percentage(value):
            raise ValueError("Batarya seviyesi 0 ile 100 arasında olmalıdır.")
        self._battery_level = value

    @property
    def consumption_kwh_per_km(self):
        return self._consumption_kwh_per_km

    # Km başına tüketim pozitif olmalıdır
    @consumption_kwh_per_km.setter
    def consumption_kwh_per_km(self, value):
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValueError("Tüketim değeri 0'dan büyük bir sayı olmalıdır.")
        self._consumption_kwh_per_km = value

    @property
    def status(self):
        return self._status

    # Durum sadece VehicleStatus değeri olabilir
    @status.setter
    def status(self, value):
        if not isinstance(value, VehicleStatus):
            raise TypeError("Durum VehicleStatus türünde olmalıdır.")
        self._status = value

    # Aracın tür adını alt sınıf döndürür
    @abstractmethod
    def vehicle_type(self):
        pass

    # Mevcut bataryayla gidilebilecek tahmini menzili alt sınıf hesaplar
    @abstractmethod
    def estimate_range_km(self):
        pass

    # Araç şu an sefere çıkabilir mi
    def is_available(self):
        return self._status == VehicleStatus.AVAILABLE

    # Bataryada kalan enerjiyi kWh olarak verir
    def remaining_energy_kwh(self):
        return self._battery_capacity_kwh * self._battery_level / 100

    # Batarya verilen eşiğin altında mı
    def needs_charge(self, threshold=20):
        return self._battery_level < threshold

    # Bugüne kadar oluşturulan toplam araç sayısını verir
    @classmethod
    def get_created_count(cls):
        return VehicleBase._created_count

    # Sözlükten (dışarıdan gelen veriden) alt sınıf nesnesi üretir
    @classmethod
    def from_dict(cls, data):
        return cls(**data)

    # Enerji ve tüketimden menzil hesaplar
    @staticmethod
    def calculate_range(energy_kwh, consumption_kwh_per_km):
        return round(energy_kwh / consumption_kwh_per_km, 1)

    # Yüzde değerinin 0-100 aralığında olup olmadığını kontrol eder
    @staticmethod
    def is_valid_percentage(value):
        return isinstance(value, (int, float)) and 0 <= value <= 100

    def __str__(self):
        return f"{self.vehicle_type()} [{self._plate}] %{self._battery_level} - {self._status.value}"
