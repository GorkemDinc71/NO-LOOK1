from app.modules.module_1.base import VehicleBase, VehicleStatus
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

    # Otomobilde menzil doğrudan tüketimden hesaplanır
    def estimate_range_km(self):
        return VehicleBase.calculate_range(self.remaining_energy_kwh(), self._consumption_kwh_per_km)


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

    # Yük nedeniyle tüketim %15 artar, menzil kısalır
    def estimate_range_km(self):
        return VehicleBase.calculate_range(self.remaining_energy_kwh(), self._consumption_kwh_per_km * ElectricVan.LOAD_FACTOR)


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

    # Dolu minibüste tüketim %30 artar, menzil kısalır
    def estimate_range_km(self):
        return VehicleBase.calculate_range(self.remaining_energy_kwh(), self._consumption_kwh_per_km * ElectricMinibus.PASSENGER_FACTOR)


# Araç iş kurallarını repository üzerinden yürüten servis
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
            raise ValueError(f"{vehicle.plate} plakası zaten kayıtlı.")
        self._repository.add(vehicle)
        return vehicle

    # Aracın izin verilen alanlarını günceller, doğrulamayı setter'lar yapar
    def update_vehicle(self, vehicle_id, **changes):
        vehicle = self._repository.find_by_id(vehicle_id)
        unknown = [name for name in changes if name not in VehicleService.UPDATABLE_FIELDS]
        if unknown:
            raise ValueError(f"Güncellenemeyen alan(lar): {', '.join(unknown)}")
        if "plate" in changes and self._plate_in_use(changes["plate"], ignore_id=vehicle_id):
            raise ValueError(f"{changes['plate']} plakası başka bir araçta kayıtlı.")
        for name, value in changes.items():
            setattr(vehicle, name, value)
        return vehicle

    # Aracın durumunu kurala uygunsa değiştirir
    def change_status(self, vehicle_id, new_status):
        vehicle = self._repository.find_by_id(vehicle_id)
        if not isinstance(new_status, VehicleStatus):
            raise TypeError("Durum VehicleStatus türünde olmalıdır.")
        if not VehicleService._is_transition_allowed(vehicle.status, new_status):
            raise ValueError(f"{vehicle.status.value} durumundan {new_status.value} durumuna geçilemez.")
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
