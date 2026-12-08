import json

from app.modules.module_1.implementations import ElectricCar, ElectricMinibus, ElectricScooter, ElectricVan
from app.modules.module_1.repository import VehicleRepository


# Araçları JSON dosyasına kaydeden ve dosyadan yükleyen sınıf
class VehicleJsonStorage:
    VEHICLE_CLASSES = {vehicle_class.__name__: vehicle_class for vehicle_class in (ElectricCar, ElectricVan, ElectricMinibus, ElectricScooter)}

    def __init__(self, file_path):
        if not isinstance(file_path, str) or not file_path.strip():
            raise ValueError("Dosya yolu boş olmayan bir metin olmalıdır.")
        self._file_path = file_path

    @property
    def file_path(self):
        return self._file_path

    # Repository'deki tüm araçları dosyaya yazar ve kayıt sayısını döndürür
    def save(self, repository):
        records = [vehicle.to_dict() for vehicle in repository.get_all()]
        with open(self._file_path, "w", encoding="utf-8") as file:
            json.dump(records, file, ensure_ascii=False, indent=2)
        return len(records)

    # Tek bir kaydı türüne uygun alt sınıf nesnesine çevirir
    @classmethod
    def build_vehicle(cls, record):
        if not isinstance(record, dict):
            raise ValueError("Her kayıt bir sözlük olmalıdır.")
        vehicle_class = cls.VEHICLE_CLASSES.get(record.get("type"))
        if vehicle_class is None:
            raise ValueError(f"Bilinmeyen araç türü: {record.get('type')}")
        return vehicle_class.from_dict(record)

    # Dosyadaki araçları yeni bir repository'ye yükler
    def load(self):
        with open(self._file_path, encoding="utf-8") as file:
            records = json.load(file)
        if not isinstance(records, list):
            raise ValueError("Dosya içeriği bir kayıt listesi olmalıdır.")
        repository = VehicleRepository()
        repository.add_many([VehicleJsonStorage.build_vehicle(record) for record in records])
        return repository
