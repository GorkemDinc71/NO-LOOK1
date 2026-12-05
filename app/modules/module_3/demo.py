from datetime import date

from app.modules.module_3.base import InvalidTripError
from app.modules.module_3.implementations import (
    DeliveryTrip, PassengerTrip, ServiceTrip, NightTrip, EmergencyTrip, LongHaulTrip, TripService,
)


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
    report = service.trip_report(date(2026, 12, 1), date(2026, 12, 6))
    print("Rapor:", report)


# Batarya yeterlilik kontrolünü gösterir
def demo_battery_check(service):
    print_title("Batarya kontrolü")
    for level in (90, 40, 10):
        print(f"Seviye %{level}: sefer 6 başlatılabilir mi? {service.can_start(6, level)}")
    print("Şarj gerekli mi (%15)?", TripService.needs_charging(15))


# Demo senaryosunu çalıştırır
def main():
    service = TripService.with_new_repository()
    trips = load_sample_trips(service)
    demo_polymorphism(trips)
    demo_status_flow(service)
    demo_error_handling(service)
    demo_service_queries(service)
    demo_battery_check(service)


if __name__ == "__main__":
    main()
