from app.modules.module_1.base import VehicleBase, VehicleStatus


# Koltuk sayısı olan elektrikli otomobil
class ElectricCar(VehicleBase):
    def __init__(self, vehicle_id, plate, model, battery_capacity_kwh, battery_level, seat_count, consumption_kwh_per_km, status=VehicleStatus.AVAILABLE):
        super().__init__(vehicle_id, plate, model, battery_capacity_kwh, battery_level, status)
        self.seat_count = seat_count
        self.consumption_kwh_per_km = consumption_kwh_per_km

    @property
    def seat_count(self):
        return self._seat_count

    # Koltuk sayısı pozitif tam sayı olmalıdır
    @seat_count.setter
    def seat_count(self, value):
        if not isinstance(value, int) or value <= 0:
            raise ValueError("Koltuk sayısı pozitif bir tam sayı olmalıdır.")
        self._seat_count = value

    @property
    def consumption_kwh_per_km(self):
        return self._consumption_kwh_per_km

    # Km başına tüketim pozitif olmalıdır
    @consumption_kwh_per_km.setter
    def consumption_kwh_per_km(self, value):
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValueError("Tüketim değeri 0'dan büyük bir sayı olmalıdır.")
        self._consumption_kwh_per_km = value

    # Tür adını döndürür
    def vehicle_type(self):
        return "ElectricCar"

    # Kalan enerjiyi tüketime bölerek menzil bulur
    def estimate_range_km(self):
        remaining_kwh = self._battery_capacity_kwh * self._battery_level / 100
        return round(remaining_kwh / self._consumption_kwh_per_km, 1)
