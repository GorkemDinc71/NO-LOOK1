from abc import ABC, abstractmethod
from enum import Enum

from app.modules.module_1.exceptions import InsufficientBatteryError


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

    # Yük, yolcu ya da hız gibi etkenleri katan gerçek km başı tüketimi alt sınıf hesaplar
    @abstractmethod
    def effective_consumption(self):
        pass

    # Aracın türüne özgü kapasite bilgisini alt sınıf yazar
    @abstractmethod
    def capacity_summary(self):
        pass

    # Kalan enerjiyle gidilebilecek tahmini menzil
    def estimate_range_km(self):
        return VehicleBase.calculate_range(self.remaining_energy_kwh(), self.effective_consumption())

    # Araç şu an sefere çıkabilir mi
    def is_available(self):
        return self._status == VehicleStatus.AVAILABLE

    # Bataryada kalan enerjiyi kWh olarak verir
    def remaining_energy_kwh(self):
        return self._battery_capacity_kwh * self._battery_level / 100

    # Batarya verilen eşiğin altında mı
    def needs_charge(self, threshold=20):
        return self._battery_level < threshold

    # Mevcut batarya bu mesafe için yeterli mi
    def can_travel(self, distance_km):
        VehicleBase.validate_distance(distance_km)
        return distance_km <= self.estimate_range_km()

    # Mesafe sonunda kalacak tahmini batarya seviyesini hesaplar
    def level_after_trip(self, distance_km):
        VehicleBase.validate_distance(distance_km)
        used_percent = distance_km * self.effective_consumption() / self._battery_capacity_kwh * 100
        return round(max(0, self._battery_level - used_percent), 1)

    # Gidilen mesafe kadar batarya yüzdesini düşürür
    def consume_battery(self, distance_km):
        if not self.can_travel(distance_km):
            raise InsufficientBatteryError("Batarya bu mesafe için yetersiz.")
        self.battery_level = self.level_after_trip(distance_km)
        return self._battery_level

    # Bataryayı hedef seviyeye çıkarır, düşürmeye izin vermez
    def charge_to(self, target_level):
        if not VehicleBase.is_valid_percentage(target_level):
            raise ValueError("Hedef seviye 0 ile 100 arasında olmalıdır.")
        if target_level < self._battery_level:
            raise ValueError("Hedef seviye mevcut seviyeden düşük olamaz.")
        self.battery_level = target_level

    # Aracı JSON'a yazılabilir sözlüğe çevirir, alt sınıflar kendi alanlarını ekler
    def to_dict(self):
        return {"type": self.vehicle_type(), "vehicle_id": self._vehicle_id, "plate": self._plate, "model": self._model, "battery_capacity_kwh": self._battery_capacity_kwh, "battery_level": self._battery_level, "consumption_kwh_per_km": self._consumption_kwh_per_km, "status": self._status.value}

    # Bugüne kadar oluşturulan toplam araç sayısını verir
    @classmethod
    def get_created_count(cls):
        return VehicleBase._created_count

    # Sözlükten alt sınıf nesnesi üretir, durum metin olarak gelirse çevirir
    @classmethod
    def from_dict(cls, data):
        fields = {key: value for key, value in data.items() if key != "type"}
        if isinstance(fields.get("status"), str):
            fields["status"] = VehicleStatus(fields["status"])
        return cls(**fields)

    # Enerji ve tüketimden menzil hesaplar
    @staticmethod
    def calculate_range(energy_kwh, consumption_kwh_per_km):
        return round(energy_kwh / consumption_kwh_per_km, 1)

    # Yüzde değerinin 0-100 aralığında olup olmadığını kontrol eder
    @staticmethod
    def is_valid_percentage(value):
        return isinstance(value, (int, float)) and 0 <= value <= 100

    # Mesafenin pozitif bir sayı olduğunu doğrular
    @staticmethod
    def validate_distance(distance_km):
        if not isinstance(distance_km, (int, float)) or distance_km <= 0:
            raise ValueError("Mesafe 0'dan büyük bir sayı olmalıdır.")

    def __str__(self):
        return f"{self.vehicle_type()} [{self._plate}] %{self._battery_level} - {self._status.value} ({self.capacity_summary()})"
