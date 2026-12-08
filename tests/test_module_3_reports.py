import unittest
from datetime import date

from app.modules.module_3.implementations import DeliveryTrip, PassengerTrip, ServiceTrip
from app.modules.module_3.reports import TripAnalytics


# Analiz ve rapor sınıfı testleri
class TestTripAnalytics(unittest.TestCase):
    # Örnek seferlerle analiz nesnesi hazırlar
    def setUp(self):
        self.trips = [
            DeliveryTrip(1, "V1", "Ali", 100, date(2026, 12, 1), 3),
            PassengerTrip(2, "V2", "Ali", 40, date(2026, 12, 9), 5),
            ServiceTrip(3, "V1", "Can", 60, date(2026, 11, 20), "Merkez"),
            DeliveryTrip(4, "V3", "Ali", 20, date(2026, 12, 15), 1),
        ]
        for trip in self.trips[:3]:
            trip.start()
            trip.complete()
        self.analytics = TripAnalytics.from_trips(self.trips)

    # Sürücü özeti sayıları doğru verir
    def test_driver_summary(self):
        summary = self.analytics.driver_summary("Ali")
        self.assertEqual(summary["trip_count"], 3)
        self.assertEqual(summary["completed"], 2)
        self.assertEqual(summary["total_km"], 140)
        self.assertEqual(summary["average_km"], 70.0)

    # Seferi olmayan sürücü için sıfır döner
    def test_driver_summary_unknown(self):
        summary = self.analytics.driver_summary("Yok")
        self.assertEqual(summary["trip_count"], 0)
        self.assertEqual(summary["completion_rate"], 0.0)

    # Aylık km sadece tamamlananları sayar
    def test_monthly_km(self):
        self.assertEqual(self.analytics.monthly_km(2026, 12), 140)
        self.assertEqual(self.analytics.monthly_km(2026, 11), 60)

    # Seferi olmayan ayda sonuç sıfırdır
    def test_monthly_km_empty_month(self):
        self.assertEqual(self.analytics.monthly_km(2026, 1), 0)

    # En çok sefer yapan sürücü bulunur
    def test_busiest_driver(self):
        self.assertEqual(self.analytics.busiest_driver(), "Ali")

    # Boş depoda en yoğun sürücü yoktur
    def test_busiest_driver_empty(self):
        self.assertIsNone(TripAnalytics.from_trips([]).busiest_driver())

    # Türe göre ortalama mesafe hesaplanır
    def test_average_distance_by_type(self):
        self.assertEqual(self.analytics.average_distance_by_type()["Delivery"], 60.0)

    # Arama birden fazla ölçütü birlikte uygular
    def test_search_combined_filters(self):
        found = self.analytics.search(driver_name="Ali", status="completed", min_km=50)
        self.assertEqual([t.trip_id for t in found], [1])

    # Ölçüt verilmezse tüm seferler döner
    def test_search_without_filters(self):
        self.assertEqual(len(self.analytics.search()), 4)

    # Yüzde hesabı sıfıra bölmeyi güvenle ele alır
    def test_percent_zero_total(self):
        self.assertEqual(TripAnalytics.percent(1, 0), 0.0)
        self.assertEqual(TripAnalytics.percent(1, 4), 25.0)

    # Boş listenin ortalaması sıfırdır
    def test_average_empty(self):
        self.assertEqual(TripAnalytics.average([]), 0.0)


if __name__ == "__main__":
    unittest.main()
