import unittest
from datetime import date

from app.modules.module_3.base import TripBase, InvalidTripError
from app.modules.module_3.implementations import (
    DeliveryTrip, PassengerTrip, ServiceTrip, NightTrip, EmergencyTrip, LongHaulTrip, TripService,
)
from app.modules.module_3.repository import TripRepository

D = date(2026, 12, 5)


# Test için basit bir servis üretir
def make_service():
    return TripService.with_new_repository()


# Sefer oluşturma testleri
class TestTripCreation(unittest.TestCase):
    # Teslimat seferi alanları doğru atanır
    def test_create_delivery_trip(self):
        trip = DeliveryTrip(1, "V1", "Ali", 100, D, 4)
        self.assertEqual(trip.driver_name, "Ali")
        self.assertEqual(trip.status, "planned")
        self.assertEqual(trip.delivery_count, 4)

    # Soyut taban sınıf doğrudan üretilemez
    def test_base_class_is_abstract(self):
        with self.assertRaises(TypeError):
            TripBase(1, "V1", "Ali", 10, D)

    # Boş sürücü adı reddedilir
    def test_empty_driver_rejected(self):
        with self.assertRaises(InvalidTripError):
            PassengerTrip(1, "V1", "  ", 10, D, 2)

    # Negatif mesafe reddedilir
    def test_negative_distance_rejected(self):
        with self.assertRaises(InvalidTripError):
            ServiceTrip(1, "V1", "Ali", -5, D, "Ankara")

    # Geçersiz tarih türü reddedilir
    def test_invalid_date_rejected(self):
        with self.assertRaises(InvalidTripError):
            ServiceTrip(1, "V1", "Ali", 5, "2026-12-05", "Ankara")

    # Geçersiz durum reddedilir
    def test_invalid_status_rejected(self):
        with self.assertRaises(InvalidTripError):
            DeliveryTrip(1, "V1", "Ali", 5, D, 1, status="flying")

    # Sözlükten sefer üretilir
    def test_from_dict(self):
        data = dict(trip_id=3, vehicle_id="V2", driver_name="Can", distance_km=40, trip_date=D, service_area="Çorum")
        self.assertEqual(ServiceTrip.from_dict(data).service_area, "Çorum")


# Durum geçişi testleri
class TestStatusTransitions(unittest.TestCase):
    # planned -> active -> completed akışı çalışır
    def test_full_flow(self):
        trip = DeliveryTrip(1, "V1", "Ali", 10, D, 1)
        trip.start()
        self.assertEqual(trip.status, "active")
        trip.complete()
        self.assertEqual(trip.status, "completed")

    # İptal edilen sefer yeniden başlatılamaz
    def test_cancelled_cannot_restart(self):
        trip = DeliveryTrip(1, "V1", "Ali", 10, D, 1)
        trip.cancel()
        with self.assertRaises(InvalidTripError):
            trip.start()

    # Başlamamış sefer tamamlanamaz
    def test_complete_without_start_fails(self):
        with self.assertRaises(InvalidTripError):
            DeliveryTrip(1, "V1", "Ali", 10, D, 1).complete()

    # Tamamlanan sefer iptal edilemez
    def test_completed_cannot_cancel(self):
        trip = DeliveryTrip(1, "V1", "Ali", 10, D, 1)
        trip.start()
        trip.complete()
        with self.assertRaises(InvalidTripError):
            trip.cancel()


# Batarya tüketimi testleri
class TestBatteryUsage(unittest.TestCase):
    # Teslimat seferi mesafe ve durak ile hesaplanır
    def test_delivery_usage(self):
        self.assertAlmostEqual(DeliveryTrip(1, "V1", "Ali", 100, D, 4).calculate_battery_usage(), 22.0)

    # Gece seferi aynı mesafede %20 fazla tüketir
    def test_night_trip_is_twenty_percent_higher(self):
        base = ServiceTrip(1, "V1", "Ali", 100, D, "X").calculate_battery_usage()
        night = NightTrip(2, "V1", "Ali", 100, D, 23).calculate_battery_usage()
        self.assertAlmostEqual(night, 100 * 0.20 * 1.2)
        self.assertGreater(night, base)

    # Çok biçimlilik: aynı çağrı farklı türlerde farklı sonuç verir
    def test_polymorphism(self):
        trips = [
            DeliveryTrip(1, "V1", "Ali", 50, D, 2),
            PassengerTrip(2, "V1", "Ali", 50, D, 10),
            EmergencyTrip(3, "V1", "Ali", 50, D, 3),
            LongHaulTrip(4, "V1", "Ali", 50, D, 2),
        ]
        results = {t.get_trip_type(): t.calculate_battery_usage() for t in trips}
        self.assertEqual(len(set(results.values())), 4)

    # Geçersiz öncelik reddedilir
    def test_invalid_priority(self):
        with self.assertRaises(InvalidTripError):
            EmergencyTrip(1, "V1", "Ali", 10, D, 5)

    # Geçersiz saat reddedilir
    def test_invalid_hour(self):
        with self.assertRaises(InvalidTripError):
            NightTrip(1, "V1", "Ali", 10, D, 25)


# Repository testleri
class TestRepository(unittest.TestCase):
    # Her testte temiz bir depo kurar
    def setUp(self):
        self.repo = TripRepository()
        self.repo.add(DeliveryTrip(1, "V1", "Ali", 10, date(2026, 12, 1), 1))
        self.repo.add(PassengerTrip(2, "V2", "Can", 20, date(2026, 12, 5), 3))

    # Ekleme ve id ile bulma çalışır
    def test_add_and_get(self):
        self.assertEqual(self.repo.get_by_id(2).driver_name, "Can")
        self.assertEqual(self.repo.count(), 2)

    # Aynı id ikinci kez eklenemez
    def test_duplicate_id_rejected(self):
        with self.assertRaises(InvalidTripError):
            self.repo.add(self.repo.get_by_id(1))

    # Silme çalışır, olmayan kayıt hata verir
    def test_remove(self):
        self.repo.remove(1)
        self.assertIsNone(self.repo.get_by_id(1))
        with self.assertRaises(InvalidTripError):
            self.repo.remove(1)

    # Araca göre filtreleme çalışır
    def test_filter_by_vehicle(self):
        self.assertEqual(len(self.repo.filter_by_vehicle("V1")), 1)

    # Tarih aralığına göre filtreleme çalışır
    def test_filter_by_date_range(self):
        self.assertEqual(len(self.repo.filter_by_date_range(date(2026, 12, 2), date(2026, 12, 9))), 1)

    # Ters tarih aralığı hata verir
    def test_reversed_range_rejected(self):
        with self.assertRaises(InvalidTripError):
            self.repo.filter_by_date_range(date(2026, 12, 9), date(2026, 12, 2))


# Servis testleri
class TestTripService(unittest.TestCase):
    # Her testte örnek seferlerle servis kurar
    def setUp(self):
        self.service = make_service()
        self.service.create_trip(DeliveryTrip(1, "V1", "Ali", 100, D, 4))
        self.service.create_trip(ServiceTrip(2, "V2", "Ali", 50, D, "Ankara"))
        self.service.create_trip(PassengerTrip(3, "V1", "Can", 30, D, 5))

    # Sürücünün toplam km değeri sadece tamamlananları sayar
    def test_total_km_by_driver(self):
        self.service.start_trip(1)
        self.service.complete_trip(1)
        self.assertEqual(self.service.total_km_by_driver("Ali"), 100)

    # Olmayan sefer hata verir
    def test_unknown_trip(self):
        with self.assertRaises(InvalidTripError):
            self.service.start_trip(99)

    # İptal oranı doğru hesaplanır
    def test_cancellation_rate(self):
        self.service.cancel_trip(2)
        self.assertAlmostEqual(self.service.cancellation_rate(), 100 / 3)

    # Batarya yeterliliği kontrol edilir
    def test_can_start(self):
        self.assertTrue(self.service.can_start(1, 50))
        self.assertFalse(self.service.can_start(1, 10))

    # Rapor sayıları doğru üretilir
    def test_report(self):
        report = self.service.trip_report(date(2026, 12, 1), date(2026, 12, 10))
        self.assertEqual(report["count"], 3)
        self.assertEqual(report["by_status"]["planned"], 3)

    # En uzun sefer bulunur
    def test_longest_trip(self):
        self.assertEqual(self.service.longest_trip().trip_id, 1)

    # Araç bazlı tüketim toplanır
    def test_usage_by_vehicle(self):
        self.assertIn("V1", self.service.battery_usage_by_vehicle())

    # Düşük batarya şarj gerektirir
    def test_needs_charging(self):
        self.assertTrue(TripService.needs_charging(15))
        self.assertFalse(TripService.needs_charging(80))

    # Yeterli bataryada uygunluk kontrolü geçer
    def test_check_eligibility_ok(self):
        self.assertTrue(self.service.check_eligibility(1, 80))

    # Yetersiz batarya sefer açılmasını engeller
    def test_check_eligibility_low_battery(self):
        with self.assertRaises(InvalidTripError):
            self.service.check_eligibility(1, 10)

    # Planlı olmayan sefer için uygunluk reddedilir
    def test_check_eligibility_wrong_status(self):
        self.service.cancel_trip(1)
        with self.assertRaises(InvalidTripError):
            self.service.check_eligibility(1, 80)

    # Geçersiz batarya seviyesi reddedilir
    def test_invalid_battery_level(self):
        with self.assertRaises(InvalidTripError):
            self.service.check_eligibility(1, 150)

    # Sefer bitince kalan batarya ve şarj ihtiyacı döner
    def test_finish_trip_remaining_battery(self):
        self.service.start_trip(1)
        result = self.service.finish_trip(1, 40)
        self.assertEqual(result["remaining_battery"], 18.0)
        self.assertTrue(result["needs_charging"])

    # Kalan batarya sıfırın altına düşmez
    def test_finish_trip_never_negative(self):
        self.service.start_trip(1)
        self.assertEqual(self.service.finish_trip(1, 5)["remaining_battery"], 0.0)


if __name__ == "__main__":
    unittest.main()
