from datetime import date

from app.modules.module_3.base import InvalidTripError
from app.modules.module_3.implementations import DeliveryTrip, TripService


# Sefer öncesi uygunluğu kontrol eder, seferi yapar ve sonucu döndürür (Modül 3 adımları)
def run_trip_steps(service, trip_id, battery_level):
    print(f"Sefer {trip_id} için uygunluk ve batarya (%{battery_level}) kontrol ediliyor.")
    service.check_eligibility(trip_id, battery_level)
    service.start_trip(trip_id)
    result = service.finish_trip(trip_id, battery_level)
    print(f"Sefer tamamlandı, kalan batarya: %{result['remaining_battery']}")
    return result


# Seviye düşükse şarj oturumu planlanması gerektiğini bildirir
def report_charging_need(vehicle_id, result):
    if result["needs_charging"]:
        print(f"{vehicle_id} aracının bataryası düşük, şarj oturumu planlanmalı.")
    else:
        print(f"{vehicle_id} aracının şarja ihtiyacı yok.")


# Entegrasyon senaryosunu çalıştırır
def main():
    service = TripService.with_new_repository()
    vehicle_id, battery_level = "V1", 40
    service.create_trip(DeliveryTrip(1, vehicle_id, "Ali", 100, date(2026, 12, 10), 4))
    try:
        result = run_trip_steps(service, 1, battery_level)
        report_charging_need(vehicle_id, result)
    except InvalidTripError as error:
        print("Sefer başlatılamadı:", error)


if __name__ == "__main__":
    main()
