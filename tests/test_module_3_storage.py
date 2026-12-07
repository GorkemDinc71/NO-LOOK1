import os
import tempfile
import unittest
from datetime import date

from app.modules.module_3.base import InvalidTripError
from app.modules.module_3.implementations import DeliveryTrip, NightTrip, ServiceTrip
from app.modules.module_3.repository import TripRepository
from app.modules.module_3.storage import JsonTripStorage, TripSerializer


# JSON kaydetme ve yükleme testleri
class TestTripStorage(unittest.TestCase):
    # Her testte geçici dosya yolu ve dolu depo hazırlar
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "trips.json")
        self.repo = TripRepository()
        self.repo.add(DeliveryTrip(1, "V1", "Ali", 100, date(2026, 12, 1), 4))
        self.repo.add(NightTrip(2, "V2", "Can", 60, date(2026, 12, 2), 22))

    # Seferi sözlüğe çevirirken tür ve özel alan yazılır
    def test_to_dict_contains_type_and_extra(self):
        data = TripSerializer.to_dict(self.repo.get_by_id(1))
        self.assertEqual(data["type"], "Delivery")
        self.assertEqual(data["delivery_count"], 4)
        self.assertEqual(data["trip_date"], "2026-12-01")

    # Sözlükten doğru sınıf üretilir
    def test_from_dict_builds_correct_class(self):
        data = TripSerializer.to_dict(self.repo.get_by_id(2))
        self.assertIsInstance(TripSerializer.from_dict(data), NightTrip)

    # Bilinmeyen tür reddedilir
    def test_unknown_type_rejected(self):
        with self.assertRaises(InvalidTripError):
            TripSerializer.from_dict({"type": "Boat"})

    # Eksik alanlı kayıt reddedilir
    def test_missing_field_rejected(self):
        with self.assertRaises(InvalidTripError):
            TripSerializer.from_dict({"type": "Service", "trip_id": 1})

    # Kaydet ve yükle işlemi veriyi korur
    def test_save_and_load_round_trip(self):
        storage = JsonTripStorage(self.path)
        self.assertEqual(storage.save(self.repo), 2)
        loaded = storage.load()
        self.assertEqual(loaded.count(), 2)
        self.assertEqual(loaded.get_by_id(2).start_hour, 22)

    # Olmayan dosya hata verir
    def test_load_missing_file(self):
        with self.assertRaises(InvalidTripError):
            JsonTripStorage(self.path).load()

    # Bozuk JSON dosyası hata verir
    def test_load_invalid_json(self):
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("{bozuk")
        with self.assertRaises(InvalidTripError):
            JsonTripStorage(self.path).load()

    # Varsayılan dosya adı kullanılır
    def test_default_storage(self):
        self.assertEqual(JsonTripStorage.default()._file_path, "trips.json")

    # Servis türü de kaydedilip geri yüklenir
    def test_service_trip_round_trip(self):
        self.repo.add(ServiceTrip(3, "V3", "Ece", 25, date(2026, 12, 3), "Merkez"))
        storage = JsonTripStorage(self.path)
        storage.save(self.repo)
        self.assertEqual(storage.load().get_by_id(3).service_area, "Merkez")


if __name__ == "__main__":
    unittest.main()
