from app.modules.module_1.base import VehicleBase, VehicleStatus
from app.modules.module_1.exceptions import DuplicatePlateError, InvalidStatusTransitionError
from app.modules.module_1.repository import VehicleNotFoundError, VehicleRepository


# Koltuk sayısı olan elektrikli otomobil
class ElectricCar(VehicleBase):
    def __init__(self, vehicle_id, plate, model, battery_capacity_kwh, battery_level, consumption_kwh_per_km, seat_count, status=VehicleStatus.AVAILABLE):
        super().__init__(vehicle_id, plate, model, battery_capacity_kwh, battery_level, consumption_kwh_per_km, status)
        self.seat_count = seat_count

    @property
    def seat_count(self):
        return self._seat_count

    # Koltuk sayısı pozitif tam sayı olmalıdır
    @seat_count.setter
    def seat_count(self, value):
        if not isinstance(value, int) or value <= 0:
            raise ValueError("Koltuk sayısı pozitif bir tam sayı olmalıdır.")
        self._seat_count = value

    # Tür adını döndürür
    def vehicle_type(self):
        return "ElectricCar"

    # Otomobilde ek yük etkisi yoktur, tüketim olduğu gibi kullanılır
    def effective_consumption(self):
        return self._consumption_kwh_per_km

    # Koltuk sayısını yazar
    def capacity_summary(self):
        return f"{self._seat_count} koltuk"

    # Koltuk sayısını sözlüğe ekler
    def to_dict(self):
        data = super().to_dict()
        data["seat_count"] = self._seat_count
        return data


# Yük kapasitesi olan elektrikli van
class ElectricVan(VehicleBase):
    LOAD_FACTOR = 1.15

    def __init__(self, vehicle_id, plate, model, battery_capacity_kwh, battery_level, consumption_kwh_per_km, cargo_capacity_kg, status=VehicleStatus.AVAILABLE):
        super().__init__(vehicle_id, plate, model, battery_capacity_kwh, battery_level, consumption_kwh_per_km, status)
        self.cargo_capacity_kg = cargo_capacity_kg

    @property
    def cargo_capacity_kg(self):
        return self._cargo_capacity_kg

    # Yük kapasitesi pozitif olmalıdır
    @cargo_capacity_kg.setter
    def cargo_capacity_kg(self, value):
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValueError("Yük kapasitesi 0'dan büyük bir sayı olmalıdır.")
        self._cargo_capacity_kg = value

    # Tür adını döndürür
    def vehicle_type(self):
        return "ElectricVan"

    # Yük nedeniyle tüketim %15 artar
    def effective_consumption(self):
        return self._consumption_kwh_per_km * ElectricVan.LOAD_FACTOR

    # Yük kapasitesini yazar
    def capacity_summary(self):
        return f"{self._cargo_capacity_kg} kg yük"

    # Yük kapasitesini sözlüğe ekler
    def to_dict(self):
        data = super().to_dict()
        data["cargo_capacity_kg"] = self._cargo_capacity_kg
        return data


# Yolcu kapasitesi olan elektrikli minibüs
class ElectricMinibus(VehicleBase):
    PASSENGER_FACTOR = 1.30

    def __init__(self, vehicle_id, plate, model, battery_capacity_kwh, battery_level, consumption_kwh_per_km, passenger_capacity, status=VehicleStatus.AVAILABLE):
        super().__init__(vehicle_id, plate, model, battery_capacity_kwh, battery_level, consumption_kwh_per_km, status)
        self.passenger_capacity = passenger_capacity

    @property
    def passenger_capacity(self):
        return self._passenger_capacity

    # Yolcu kapasitesi pozitif tam sayı olmalıdır
    @passenger_capacity.setter
    def passenger_capacity(self, value):
        if not isinstance(value, int) or value <= 0:
            raise ValueError("Yolcu kapasitesi pozitif bir tam sayı olmalıdır.")
        self._passenger_capacity = value

    # Tür adını döndürür
    def vehicle_type(self):
        return "ElectricMinibus"

    # Dolu minibüste tüketim %30 artar
    def effective_consumption(self):
        return self._consumption_kwh_per_km * ElectricMinibus.PASSENGER_FACTOR

    # Yolcu kapasitesini yazar
    def capacity_summary(self):
        return f"{self._passenger_capacity} yolcu"

    # Yolcu kapasitesini sözlüğe ekler
    def to_dict(self):
        data = super().to_dict()
        data["passenger_capacity"] = self._passenger_capacity
        return data


# Azami hızı olan elektrikli scooter
class ElectricScooter(VehicleBase):
    FAST_SPEED_KMH = 25
    FAST_FACTOR = 1.20

    def __init__(self, vehicle_id, plate, model, battery_capacity_kwh, battery_level, consumption_kwh_per_km, max_speed_kmh, status=VehicleStatus.AVAILABLE):
        super().__init__(vehicle_id, plate, model, battery_capacity_kwh, battery_level, consumption_kwh_per_km, status)
        self.max_speed_kmh = max_speed_kmh

    @property
    def max_speed_kmh(self):
        return self._max_speed_kmh

    # Azami hız 0 ile 100 km/s arasında olmalıdır
    @max_speed_kmh.setter
    def max_speed_kmh(self, value):
        if not isinstance(value, (int, float)) or not 0 < value <= 100:
            raise ValueError("Azami hız 0 ile 100 km/s arasında olmalıdır.")
        self._max_speed_kmh = value

    # Tür adını döndürür
    def vehicle_type(self):
        return "ElectricScooter"

    # Hızlı scooter %20 fazla tüketir
    def effective_consumption(self):
        if self._max_speed_kmh > ElectricScooter.FAST_SPEED_KMH:
            return self._consumption_kwh_per_km * ElectricScooter.FAST_FACTOR
        return self._consumption_kwh_per_km

    # Azami hızı yazar
    def capacity_summary(self):
        return f"azami {self._max_speed_kmh} km/s"

    # Azami hızı sözlüğe ekler
    def to_dict(self):
        data = super().to_dict()
        data["max_speed_kmh"] = self._max_speed_kmh
        return data


# Araç iş kurallarını
class VehicleService:
    UPDATABLE_FIELDS = ("plate", "battery_level", "battery_capacity_kwh", "consumption_kwh_per_km")

    def __init__(self, repository):
        if not isinstance(repository, VehicleRepository):
            raise TypeError("Servis bir VehicleRepository ile çalışmalıdır.")
        self._repository = repository

    # Plakadaki boşlukları silip büyük harfe çevirir
    @staticmethod
    def _normalize_plate(plate):
        return "".join(plate.split()).upper()

    # Plaka başka bir araçta kullanılıyor mu kontrol eder
    def _plate_in_use(self, plate, ignore_id=None):
        normalized = VehicleService._normalize_plate(plate)
        return any(VehicleService._normalize_plate(v.plate) == normalized and v.vehicle_id != ignore_id for v in self._repository.get_all())

    # Bakımdaki araç önce müsait duruma alınmadan sefere ya da şarja geçemez
    @staticmethod
    def _is_transition_allowed(current, new):
        if current == new:
            return False
        return not (current == VehicleStatus.MAINTENANCE and new in (VehicleStatus.ON_TRIP, VehicleStatus.CHARGING))

    # Yeni aracı plaka tekrarını denetleyerek ekler
    def add_vehicle(self, vehicle):
        if self._plate_in_use(vehicle.plate):
            raise DuplicatePlateError(f"{vehicle.plate} plakası zaten kayıtlı.")
        self._repository.add(vehicle)
        return vehicle

    # Aracın izin verilen alanlarını günceller, doğrulamayı setter'lar yapar
    def update_vehicle(self, vehicle_id, **changes):
        vehicle = self._repository.find_by_id(vehicle_id)
        unknown = [name for name in changes if name not in VehicleService.UPDATABLE_FIELDS]
        if unknown:
            raise ValueError(f"Güncellenemeyen alan(lar): {', '.join(unknown)}")
        if "plate" in changes and self._plate_in_use(changes["plate"], ignore_id=vehicle_id):
            raise DuplicatePlateError(f"{changes['plate']} plakası başka bir araçta kayıtlı.")
        for name, value in changes.items():
            setattr(vehicle, name, value)
        return vehicle

    # Aracın durumunu kurala uygunsa değiştirir
    def change_status(self, vehicle_id, new_status):
        vehicle = self._repository.find_by_id(vehicle_id)
        if not isinstance(new_status, VehicleStatus):
            raise TypeError("Durum VehicleStatus türünde olmalıdır.")
        if not VehicleService._is_transition_allowed(vehicle.status, new_status):
            raise InvalidStatusTransitionError(f"{vehicle.status.value} durumundan {new_status.value} durumuna geçilemez.")
        vehicle.status = new_status
        return vehicle

    # Aracı kayıttan siler
    def remove_vehicle(self, vehicle_id):
        self._repository.remove(vehicle_id)

    # Plakaya göre aracı bulur, boşluk ve harf farkını yok sayar
    def find_by_plate(self, plate):
        normalized = VehicleService._normalize_plate(plate)
        for vehicle in self._repository.get_all():
            if VehicleService._normalize_plate(vehicle.plate) == normalized:
                return vehicle
        raise VehicleNotFoundError(f"{plate} plakalı araç bulunamadı.")

    # Duruma göre araçları listeler
    def list_by_status(self, status):
        return self._repository.filter_by_status(status)

    # Araç türüne göre araçları listeler
    def list_by_type(self, vehicle_class):
        return self._repository.filter_by_type(vehicle_class)

    # Bataryası eşiğin altındaki araçları en düşükten başlayarak listeler
    def list_low_battery(self, threshold):
        if not VehicleBase.is_valid_percentage(threshold):
            raise ValueError("Eşik değeri 0 ile 100 arasında olmalıdır.")
        low = [vehicle for vehicle in self._repository.get_all() if vehicle.needs_charge(threshold)]
        return sorted(low, key=lambda vehicle: vehicle.battery_level)

    # Araç müsait ve bataryası bu mesafeye yetiyorsa seferi uygun bulur
    def check_trip_eligibility(self, vehicle_id, distance_km):
        vehicle = self._repository.find_by_id(vehicle_id)
        return vehicle.is_available() and vehicle.can_travel(distance_km)

    # Sefer sonrası aracın bataryasını mesafeye göre düşürür
    def consume_battery(self, vehicle_id, distance_km):
        vehicle = self._repository.find_by_id(vehicle_id)
        vehicle.consume_battery(distance_km)
        return vehicle

    # Aracın bataryasını hedef seviyeye çıkarır
    def charge_vehicle(self, vehicle_id, target_level):
        vehicle = self._repository.find_by_id(vehicle_id)
        vehicle.charge_to(target_level)
        return vehicle

    # Aracı bakıma alır, bakımdaki araç kullanılamaz duruma geçer
    def send_to_maintenance(self, vehicle_id):
        return self.change_status(vehicle_id, VehicleStatus.MAINTENANCE)

    # Araçları tahmini menzile göre sıralar
    def list_sorted_by_range(self, descending=True):
        return sorted(self._repository.get_all(), key=lambda vehicle: vehicle.estimate_range_km(), reverse=descending)

    # Filonun genel durumunu sözlük olarak özetler
    def fleet_summary(self):
        vehicles = self._repository.get_all()
        average = round(sum(vehicle.battery_level for vehicle in vehicles) / len(vehicles), 1) if vehicles else 0
        remaining = round(sum(vehicle.remaining_energy_kwh() for vehicle in vehicles), 1)
        return {"total": len(vehicles), "by_status": self._repository.count_by_status(), "by_type": self._repository.count_by_type(), "average_battery": average, "total_remaining_kwh": remaining}

    # Mesafeye uygun müsait araçları sefer sonunda en çok bataryası kalacak şekilde sıralar
    def suggest_vehicles(self, distance_km):
        candidates = [vehicle for vehicle in self._repository.get_all() if vehicle.is_available() and vehicle.can_travel(distance_km)]
        return sorted(candidates, key=lambda vehicle: vehicle.level_after_trip(distance_km), reverse=True)

    # Araç türü başına ortalama batarya seviyesini hesaplar
    def average_battery_by_type(self):
        levels = {}
        for vehicle in self._repository.get_all():
            levels.setdefault(vehicle.vehicle_type(), []).append(vehicle.battery_level)
        return {name: round(sum(values) / len(values), 1) for name, values in levels.items()}

    # Model ya da plakasında aranan metin geçen araçları bulur
    def search(self, text):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Arama metni boş olmayan bir metin olmalıdır.")
        keyword = text.strip().lower()
        return [vehicle for vehicle in self._repository.get_all() if keyword in vehicle.model.lower() or keyword in vehicle.plate.lower()]

    # Bakımı biten aracı tekrar müsait duruma alır
    def release_from_maintenance(self, vehicle_id):
        return self.change_status(vehicle_id, VehicleStatus.AVAILABLE)

    # Müsait ve bataryası eşiğin üstünde olan araçları listeler
    def list_ready_for_trip(self, min_battery=20):
        return [vehicle for vehicle in self._repository.get_all() if vehicle.is_available() and not vehicle.needs_charge(min_battery)]
