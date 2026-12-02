from app.modules.module_1.base import VehicleBase, VehicleStatus


# Araç bulunamadığında fırlatılan hata
class VehicleNotFoundError(Exception):
    pass


# Araç kayıtlarını sözlükte tutan repository
class VehicleRepository:
    def __init__(self):
        self._vehicles = {}

    # Kayıtlı araç sayısını verir
    def __len__(self):
        return len(self._vehicles)

    # Yeni aracı ekler, aynı id varsa hata verir
    def add(self, vehicle):
        if not isinstance(vehicle, VehicleBase):
            raise TypeError("Sadece VehicleBase türünde araç eklenebilir.")
        if vehicle.vehicle_id in self._vehicles:
            raise ValueError(f"{vehicle.vehicle_id} id'li araç zaten kayıtlı.")
        self._vehicles[vehicle.vehicle_id] = vehicle

    # Aracı id ile siler, yoksa hata verir
    def remove(self, vehicle_id):
        if vehicle_id not in self._vehicles:
            raise VehicleNotFoundError(f"{vehicle_id} id'li araç bulunamadı.")
        del self._vehicles[vehicle_id]

    # Aracı id ile bulur, yoksa hata verir
    def find_by_id(self, vehicle_id):
        if vehicle_id not in self._vehicles:
            raise VehicleNotFoundError(f"{vehicle_id} id'li araç bulunamadı.")
        return self._vehicles[vehicle_id]

    # Tüm araçları liste olarak verir
    def get_all(self):
        return list(self._vehicles.values())

    # Verilen duruma sahip araçları döndürür
    def filter_by_status(self, status):
        if not isinstance(status, VehicleStatus):
            raise TypeError("Durum VehicleStatus türünde olmalıdır.")
        return [vehicle for vehicle in self._vehicles.values() if vehicle.status == status]

    # Verilen sınıfa ait araçları döndürür
    def filter_by_type(self, vehicle_class):
        if not (isinstance(vehicle_class, type) and issubclass(vehicle_class, VehicleBase)):
            raise TypeError("Araç türü VehicleBase'ten türeyen bir sınıf olmalıdır.")
        return [vehicle for vehicle in self._vehicles.values() if isinstance(vehicle, vehicle_class)]
