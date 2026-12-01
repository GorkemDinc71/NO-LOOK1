from app.modules.module_1.base import VehicleBase, VehicleStatus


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
