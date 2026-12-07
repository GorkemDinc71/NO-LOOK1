import json
from datetime import date

from app.modules.module_3.base import InvalidTripError
from app.modules.module_3.implementations import (
    DeliveryTrip, PassengerTrip, ServiceTrip, NightTrip, EmergencyTrip, LongHaulTrip,
)
from app.modules.module_3.repository import TripRepository

# Sefer türü adından sınıf ve türe özgü alan adı eşlemesi
TRIP_TYPES = {
    "Delivery": (DeliveryTrip, "delivery_count"),
    "Passenger": (PassengerTrip, "passenger_count"),
    "Service": (ServiceTrip, "service_area"),
    "Night": (NightTrip, "start_hour"),
    "Emergency": (EmergencyTrip, "priority"),
    "LongHaul": (LongHaulTrip, "rest_stops"),
}


# Sefer nesnelerini sözlüğe ve sözlükten nesneye çeviren sınıf
class TripSerializer:
    # Seferi JSON'a yazılabilir sözlüğe çevirir
    @staticmethod
    def to_dict(trip):
        trip_type = trip.get_trip_type()
        if trip_type not in TRIP_TYPES:
            raise InvalidTripError(f"Bilinmeyen sefer türü: {trip_type}")
        extra_field = TRIP_TYPES[trip_type][1]
        return {
            "type": trip_type,
            "trip_id": trip.trip_id,
            "vehicle_id": trip.vehicle_id,
            "driver_name": trip.driver_name,
            "distance_km": trip.distance_km,
            "trip_date": trip.trip_date.isoformat(),
            "status": trip.status,
            extra_field: getattr(trip, extra_field),
        }

    # Sözlükten doğru türde sefer nesnesi üretir
    @staticmethod
    def from_dict(data):
        data = dict(data)
        trip_type = data.pop("type", None)
        if trip_type not in TRIP_TYPES:
            raise InvalidTripError(f"Bilinmeyen sefer türü: {trip_type}")
        try:
            data["trip_date"] = date.fromisoformat(data["trip_date"])
            return TRIP_TYPES[trip_type][0].from_dict(data)
        except (KeyError, TypeError, ValueError) as error:
            raise InvalidTripError(f"Bozuk sefer kaydı: {error}")


# Sefer deposunu JSON dosyasına kaydeden ve yükleyen sınıf
class JsonTripStorage:
    # Kayıt dosyasının yolunu alır
    def __init__(self, file_path):
        self._file_path = file_path

    # Varsayılan dosya adıyla depolama üretir
    @classmethod
    def default(cls):
        return cls("trips.json")

    # Depodaki tüm seferleri dosyaya yazar ve sayısını döndürür
    def save(self, repository):
        records = [TripSerializer.to_dict(trip) for trip in repository.get_all()]
        with open(self._file_path, "w", encoding="utf-8") as file:
            json.dump(records, file, ensure_ascii=False, indent=2)
        return len(records)

    # Dosyadaki seferleri depoya yükler
    def load(self, repository=None):
        repository = TripRepository() if repository is None else repository
        try:
            with open(self._file_path, encoding="utf-8") as file:
                records = json.load(file)
        except FileNotFoundError:
            raise InvalidTripError(f"Dosya bulunamadı: {self._file_path}")
        except json.JSONDecodeError:
            raise InvalidTripError("Dosya geçerli bir JSON değil.")
        for record in records:
            repository.add(TripSerializer.from_dict(record))
        return repository
