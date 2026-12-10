import os
import tempfile
from datetime import date

from app.modules.module_3.base import InvalidTripError
from app.modules.module_3.extra_trips import RefrigeratedTrip, ShuttleTrip
from app.modules.module_3.implementations import (
    DeliveryTrip, PassengerTrip, ServiceTrip, NightTrip, EmergencyTrip, LongHaulTrip, TripService,
)
from app.modules.module_3.reports import TripAnalytics
from app.modules.module_3.repository import TripRepository
from app.modules.module_3.scheduler import TripScheduler
from app.modules.module_3.storage import JsonTripStorage


# Bölüm başlığı yazdırır
def print_title(text):
    print(f"\n=== {text} ===")


# Demo için örnek seferleri servise ekler
def load_sample_trips(service):
    trips = [
        DeliveryTrip(1, "V1", "Ali", 120, date(2026, 12, 1), 6),
        PassengerTrip(2, "V2", "Ayşe", 80, date(2026, 12, 2), 12),
        ServiceTrip(3, "V1", "Ali", 45, date(2026, 12, 3), "Merkez"),
        NightTrip(4, "V3", "Can", 150, date(2026, 12, 4), 23),
        EmergencyTrip(5, "V2", "Ayşe", 30, date(2026, 12, 5), 3),
        LongHaulTrip(6, "V3", "Can", 400, date(2026, 12, 6), 3),
    ]
    for trip in trips:
        service.create_trip(trip)
    return trips


# Çok biçimlilik: aynı metot her türde farklı sonuç verir
def demo_polymorphism(trips):
    print_title("Çok biçimlilik: calculate_battery_usage()")
    for trip in trips:
        print(f"{trip.get_trip_type():<10} {trip.distance_km:>6.1f} km -> %{trip.calculate_battery_usage():.2f}")


# Kalıtımla genişletilen türlerin üst sınıfa göre farkını gösterir
def demo_extra_types():
    print_title("Kalıtımla genişletilen türler")
    plain = DeliveryTrip(20, "V5", "Ece", 100, date(2026, 12, 7), 2)
    cold = RefrigeratedTrip(21, "V5", "Ece", 100, date(2026, 12, 7), 2, -15)
    bus = PassengerTrip(22, "V6", "Ece", 50, date(2026, 12, 7), 10)
    shuttle = ShuttleTrip(23, "V6", "Ece", 50, date(2026, 12, 7), 10, 6)
    for trip in (plain, cold, bus, shuttle):
        print(f"{trip.get_trip_type():<13} %{trip.calculate_battery_usage():.2f}")


# Sefer yaşam döngüsünü gösterir
def demo_status_flow(service):
    print_title("Durum akışı")
    trip = service.start_trip(1)
    print("Başlatıldı:", trip)
    trip = service.complete_trip(1)
    print("Tamamlandı:", trip)
    print("İptal edildi:", service.cancel_trip(2))


# Hatalı girişlerin program çökmeden yakalandığını gösterir
def demo_error_handling(service):
    print_title("Hata yönetimi")
    cases = {
        "Negatif mesafe": lambda: ServiceTrip(10, "V9", "Ali", -5, date(2026, 12, 1), "X"),
        "Boş sürücü": lambda: PassengerTrip(11, "V9", "", 10, date(2026, 12, 1), 2),
        "Geçersiz saat": lambda: NightTrip(12, "V9", "Ali", 10, date(2026, 12, 1), 30),
        "İptal edilen seferi başlat": lambda: service.start_trip(2),
        "Olmayan sefer": lambda: service.start_trip(99),
        "Tamamlanmışı iptal et": lambda: service.cancel_trip(1),
    }
    for name, action in cases.items():
        try:
            action()
        except InvalidTripError as error:
            print(f"{name}: {error}")


# Servisin sorgu ve rapor metotlarını gösterir
def demo_service_queries(service):
    print_title("Servis sorguları")
    print("Ali'nin sefer sayısı:", len(service.trips_by_driver("Ali")))
    print("Ali'nin tamamlanan km:", service.total_km_by_driver("Ali"))
    print("En uzun sefer:", service.longest_trip())
    print(f"İptal oranı: %{service.cancellation_rate():.1f}")
    print("Araç bazlı tüketim:", service.battery_usage_by_vehicle())
    print("Rapor:", service.trip_report(date(2026, 12, 1), date(2026, 12, 6)))


# Sefer öncesi uygunluk ve sefer sonrası şarj ihtiyacı kontrolünü gösterir
def demo_battery_check(service):
    print_title("Batarya kontrolü ve entegrasyon metotları")
    print("Sefer 5, batarya %60 uygun mu?", service.check_eligibility(5, 60))
    service.start_trip(5)
    print("Sefer 5 bitti:", service.finish_trip(5, 60))
    try:
        service.check_eligibility(6, 10)
    except InvalidTripError as error:
        print("Sefer 6, batarya %10:", error)
    print("Şarj gerekli mi (%15)?", TripService.needs_charging(15))


# İstatistik ve arama sınıfını gösterir
def demo_analytics(analytics):
    print_title("Analiz ve raporlar")
    print("Can özeti:", analytics.driver_summary("Can"))
    print("Aralık ayı toplam km:", analytics.monthly_km(2026, 12))
    print("En çok sefer yapan:", analytics.busiest_driver())
    print("Türe göre ortalama km:", analytics.average_distance_by_type())
    found = analytics.search(vehicle_id="V3", status="planned")
    print("V3 planlı seferleri:", [t.trip_id for t in found])


# Sefer planlama, çakışma ve toplu iptali gösterir
def demo_scheduler(scheduler):
    print_title("Planlama ve toplu iptal")
    print("Can 4 Aralık'ta çakışıyor mu?", scheduler.has_conflict("Can", date(2026, 12, 4)))
    try:
        scheduler.reschedule(6, date(2026, 12, 4))
    except InvalidTripError as error:
        print("Tarih değişikliği reddedildi:", error)
    print("Sefer 3 yeni tarih:", scheduler.reschedule(3, date(2026, 12, 10)).trip_date)
    print("V3 için iptal edilen sefer sayısı:", scheduler.cancel_all_by_vehicle("V3"))


# Depoyu JSON dosyasına kaydedip geri yükler
def demo_json_storage(repository):
    print_title("JSON kaydetme ve yükleme")
    path = os.path.join(tempfile.mkdtemp(), "trips.json")
    storage = JsonTripStorage(path)
    print("Kaydedilen sefer sayısı:", storage.save(repository))
    print("Yüklenen sefer sayısı:", storage.load().count())


# Demo senaryosunu çalıştırır
def main():
    repository = TripRepository()
    service = TripService(repository)
    trips = load_sample_trips(service)
    demo_polymorphism(trips)
    demo_extra_types()
    demo_status_flow(service)
    demo_error_handling(service)
    demo_service_queries(service)
    demo_battery_check(service)
    demo_analytics(TripAnalytics(repository))
    demo_json_storage(repository)
    demo_scheduler(TripScheduler(repository))


if __name__ == "__main__":
    main()
