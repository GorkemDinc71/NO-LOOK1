import unittest
from datetime import date

from app.modules.module_3.base import InvalidTripError
from app.modules.module_3.extra_trips import RefrigeratedTrip, ShuttleTrip
from app.modules.module_3.implementations import DeliveryTrip, PassengerTrip, ServiceTrip
from app.modules.module_3.scheduler import TripScheduler


# Soğuk zincir ve servis hattı sefer türü testleri
class TestExtraTripTypes(unittest.TestCase):
    # Soğuk zincir seferi teslimat tüketimine soğutma ekler
    def test_refrigerated_adds_cooling(self):
        plain = DeliveryTrip(1, "V1", "Ali", 100, date(2026, 12, 1), 2)
        cold = RefrigeratedTrip(2, "V1", "Ali", 100, date(2026, 12, 1), 2, -10)
        self.assertAlmostEqual(cold.calculate_battery_usage() - plain.calculate_battery_usage(), 1.0)

    # Soğuk zincir seferi teslimat sınıfından türer
    def test_refrigerated_is_delivery(self):
        cold = RefrigeratedTrip(1, "V1", "Ali", 10, date(2026, 12, 1), 1, 4)
        self.assertIsInstance(cold, DeliveryTrip)
        self.assertEqual(cold.get_trip_type(), "Refrigerated")

    # Aşırı düşük sıcaklık reddedilir
    def test_refrigerated_invalid_temp(self):
        with self.assertRaises(InvalidTripError):
            RefrigeratedTrip(1, "V1", "Ali", 10, date(2026, 12, 1), 1, -50)

    # Çok yüksek sıcaklık reddedilir
    def test_refrigerated_temp_too_high(self):
        with self.assertRaises(InvalidTripError):
            RefrigeratedTrip(1, "V1", "Ali", 10, date(2026, 12, 1), 1, 25)

    # Servis hattı durak başına tüketim ekler
    def test_shuttle_adds_stops(self):
        plain = PassengerTrip(1, "V1", "Ali", 50, date(2026, 12, 1), 10)
        shuttle = ShuttleTrip(2, "V1", "Ali", 50, date(2026, 12, 1), 10, 5)
        self.assertAlmostEqual(shuttle.calculate_battery_usage() - plain.calculate_battery_usage(), 1.0)

    # Durak sayısı sıfır olamaz
    def test_shuttle_invalid_stops(self):
        with self.assertRaises(InvalidTripError):
            ShuttleTrip(1, "V1", "Ali", 50, date(2026, 12, 1), 10, 0)

    # Servis hattı seferinin durum akışı çalışır
    def test_shuttle_status_flow(self):
        shuttle = ShuttleTrip(1, "V1", "Ali", 50, date(2026, 12, 1), 10, 2)
        shuttle.start()
        shuttle.complete()
        self.assertEqual(shuttle.status, "completed")


# Sefer planlayıcı testleri
class TestTripScheduler(unittest.TestCase):
    # Örnek seferlerle planlayıcı hazırlar
    def setUp(self):
        self.trips = [
            DeliveryTrip(1, "V1", "Ali", 100, date(2026, 12, 1), 2),
            ServiceTrip(2, "V1", "Ali", 50, date(2026, 12, 3), "Merkez"),
            PassengerTrip(3, "V2", "Can", 30, date(2026, 12, 5), 4),
        ]
        self.scheduler = TripScheduler.from_trips(self.trips)

    # Planlı seferin tarihi değişir
    def test_reschedule(self):
        trip = self.scheduler.reschedule(1, date(2026, 12, 10))
        self.assertEqual(trip.trip_date, date(2026, 12, 10))

    # Aynı gün başka seferi olan sürücüye tarih verilemez
    def test_reschedule_conflict(self):
        with self.assertRaises(InvalidTripError):
            self.scheduler.reschedule(1, date(2026, 12, 3))

    # Başlamış seferin tarihi değişmez
    def test_reschedule_active_trip_rejected(self):
        self.trips[0].start()
        with self.assertRaises(InvalidTripError):
            self.scheduler.reschedule(1, date(2026, 12, 10))

    # Olmayan sefer hata verir
    def test_reschedule_unknown_trip(self):
        with self.assertRaises(InvalidTripError):
            self.scheduler.reschedule(99, date(2026, 12, 10))

    # Çakışma kontrolü kendi seferini yok sayabilir
    def test_conflict_ignores_own_trip(self):
        self.assertFalse(self.scheduler.has_conflict("Ali", date(2026, 12, 1), ignore_trip_id=1))
        self.assertTrue(self.scheduler.has_conflict("Ali", date(2026, 12, 1)))

    # İptal edilen sefer çakışma sayılmaz
    def test_cancelled_trip_not_conflict(self):
        self.trips[0].cancel()
        self.assertFalse(self.scheduler.has_conflict("Ali", date(2026, 12, 1)))

    # Araca göre toplu iptal çalışır
    def test_cancel_all_by_vehicle(self):
        self.assertEqual(self.scheduler.cancel_all_by_vehicle("V1"), 2)
        self.assertEqual(self.trips[1].status, "cancelled")
        self.assertEqual(self.trips[2].status, "planned")

    # Zaten iptal edilenler toplu iptalde sayılmaz
    def test_cancel_all_skips_finished(self):
        self.trips[0].start()
        self.trips[0].complete()
        self.assertEqual(self.scheduler.cancel_all_by_driver("Ali"), 1)

    # Yaklaşan seferler tarihe göre sıralanır
    def test_upcoming_sorted(self):
        ids = [t.trip_id for t in self.scheduler.upcoming(date(2026, 12, 1), 4)]
        self.assertEqual(ids, [1, 2, 3])

    # Yaklaşan seferler aralık sınırını dahil eder, dışını almaz
    def test_upcoming_range(self):
        self.assertEqual(len(self.scheduler.upcoming(date(2026, 12, 1), 2)), 2)
        self.assertEqual(len(self.scheduler.upcoming(date(2026, 12, 1), 1)), 1)

    # İptal edilebilirlik kontrolü durumlara bakar
    def test_is_cancellable(self):
        self.assertTrue(TripScheduler.is_cancellable(self.trips[0]))
        self.trips[0].cancel()
        self.assertFalse(TripScheduler.is_cancellable(self.trips[0]))


if __name__ == "__main__":
    unittest.main()
