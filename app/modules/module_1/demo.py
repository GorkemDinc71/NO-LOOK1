from app.modules.module_1.base import VehicleStatus
from app.modules.module_1.implementations import ElectricCar, ElectricMinibus, ElectricVan, VehicleService
from app.modules.module_1.repository import VehicleNotFoundError, VehicleRepository


# Başlık satırı yazdırır
def print_title(text):
    print(f"\n=== {text} ===")


# Araç listesini satır satır yazdırır
def print_vehicles(vehicles):
    for vehicle in vehicles:
        print(f"  {vehicle}")
    if not vehicles:
        print("  (araç yok)")


# Hatalı bir işlemi çalıştırıp hatayı gösterir, program çökmez
def try_action(description, action):
    try:
        action()
    except (ValueError, TypeError, VehicleNotFoundError) as error:
        print(f"  {description} -> {type(error).__name__}: {error}")


# Modül 1 demo senaryosunu çalıştırır
def run_demo():
    service = VehicleService(VehicleRepository())
    fleet_data = [
        (ElectricCar, dict(vehicle_id=1, plate="06 ABC 123", model="Togg T10X", battery_capacity_kwh=88, battery_level=80, consumption_kwh_per_km=0.18, seat_count=5)),
        (ElectricVan, dict(vehicle_id=2, plate="34 XYZ 34", model="eVito", battery_capacity_kwh=90, battery_level=15, consumption_kwh_per_km=0.25, cargo_capacity_kg=1000)),
        (ElectricMinibus, dict(vehicle_id=3, plate="06 BUS 06", model="eCitaro", battery_capacity_kwh=200, battery_level=55, consumption_kwh_per_km=0.9, passenger_capacity=25)),
    ]

    print_title("1. Araçları filoya ekleme")
    for vehicle_class, data in fleet_data:
        print_vehicles([service.add_vehicle(vehicle_class.from_dict(data))])
    print(f"  Toplam oluşturulan araç: {ElectricCar.get_created_count()}")

    print_title("2. Çok biçimlilik: her araç menzilini kendine göre hesaplar")
    for vehicle in service.list_by_status(VehicleStatus.AVAILABLE):
        print(f"  {vehicle.vehicle_type()}: {vehicle.estimate_range_km()} km")

    print_title("3. Plakaya göre arama")
    print_vehicles([service.find_by_plate("34xyz34")])

    print_title("4. Araç bilgisi güncelleme")
    service.update_vehicle(1, battery_level=45)
    print_vehicles([service.find_by_plate("06ABC123")])

    print_title("5. Durum değiştirme ve duruma göre listeleme")
    service.change_status(3, VehicleStatus.MAINTENANCE)
    print_vehicles(service.list_by_status(VehicleStatus.MAINTENANCE))

    print_title("6. Türe göre listeleme")
    print_vehicles(service.list_by_type(ElectricVan))

    print_title("7. Bataryası %50'nin altındaki araçlar")
    print_vehicles(service.list_low_battery(50))

    print_title("8. Hatalı girişler (program çökmez)")
    try_action("Geçersiz batarya", lambda: service.update_vehicle(1, battery_level=150))
    try_action("Aynı plaka", lambda: service.add_vehicle(ElectricCar(9, "06abc123", "Başka", 50, 50, 0.2, 4)))
    try_action("Bakımdaki araç sefere", lambda: service.change_status(3, VehicleStatus.ON_TRIP))
    try_action("Olmayan plaka", lambda: service.find_by_plate("00 AA 00"))
    try_action("Geçersiz durum", lambda: service.change_status(1, "on_trip"))


if __name__ == "__main__":
    run_demo()
