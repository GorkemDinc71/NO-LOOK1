import contextlib
import io
import json
import os
import tempfile
import unittest

from app.modules.module_1.base import VehicleBase, VehicleStatus
from app.modules.module_1.demo import run_demo, try_action
from app.modules.module_1.exceptions import DuplicatePlateError, InsufficientBatteryError, InvalidStatusTransitionError
from app.modules.module_1.implementations import ElectricCar, ElectricMinibus, ElectricScooter, ElectricVan, VehicleService
from app.modules.module_1.repository import VehicleNotFoundError, VehicleRepository
from app.modules.module_1.storage import VehicleJsonStorage


# Test için otomobil üretir, istenen alanlar değiştirilebilir
def make_car(**changes):
    data = dict(vehicle_id=1, plate="06 ABC 123", model="Togg", battery_capacity_kwh=88, battery_level=80, consumption_kwh_per_km=0.18, seat_count=5)
    data.update(changes)
    return ElectricCar(**data)


# Test için van üretir, istenen alanlar değiştirilebilir
def make_van(**changes):
    data = dict(vehicle_id=2, plate="34 XYZ 34", model="eVito", battery_capacity_kwh=90, battery_level=60, consumption_kwh_per_km=0.25, cargo_capacity_kg=1000)
    data.update(changes)
    return ElectricVan(**data)


# Test için minibüs üretir, istenen alanlar değiştirilebilir
def make_minibus(**changes):
    data = dict(vehicle_id=3, plate="06 BUS 06", model="eCitaro", battery_capacity_kwh=200, battery_level=50, consumption_kwh_per_km=0.9, passenger_capacity=25)
    data.update(changes)
    return ElectricMinibus(**data)


# Test için scooter üretir, istenen alanlar değiştirilebilir
def make_scooter(**changes):
    data = dict(vehicle_id=4, plate="06 SCT 04", model="eScoot", battery_capacity_kwh=1.5, battery_level=90, consumption_kwh_per_km=0.02, max_speed_kmh=45)
    data.update(changes)
    return ElectricScooter(**data)


class TestVehicleCreation(unittest.TestCase):
    # Otomobil alanları doğru atanır
    def test_car_creation(self):
        car = make_car()
        self.assertEqual(car.vehicle_id, 1)
        self.assertEqual(car.model, "Togg")
        self.assertEqual(car.seat_count, 5)
        self.assertEqual(car.battery_level, 80)
        self.assertEqual(car.vehicle_type(), "ElectricCar")

    # Van alanları doğru atanır
    def test_van_creation(self):
        van = make_van()
        self.assertEqual(van.cargo_capacity_kg, 1000)
        self.assertEqual(van.vehicle_type(), "ElectricVan")

    # Minibüs alanları doğru atanır
    def test_minibus_creation(self):
        minibus = make_minibus()
        self.assertEqual(minibus.passenger_capacity, 25)
        self.assertEqual(minibus.vehicle_type(), "ElectricMinibus")

    # Varsayılan durum available olur
    def test_default_status_is_available(self):
        self.assertEqual(make_car().status, VehicleStatus.AVAILABLE)

    # Durum oluşturulurken verilebilir
    def test_status_given_at_creation(self):
        self.assertEqual(make_van(status=VehicleStatus.ON_TRIP).status, VehicleStatus.ON_TRIP)

    # Plaka baştaki ve sondaki boşluklardan arındırılıp büyük harfe çevrilir
    def test_plate_is_normalized(self):
        self.assertEqual(make_car(plate="  06 abc 123 ").plate, "06 ABC 123")

    # Soyut sınıf doğrudan örneklenemez
    def test_base_class_is_abstract(self):
        with self.assertRaises(TypeError):
            VehicleBase(1, "06 A 1", "x", 50, 50, 0.2)

    # from_dict hangi sınıftan çağrılırsa o türde nesne üretir
    def test_from_dict_builds_correct_type(self):
        data = dict(vehicle_id=7, plate="06 K 07", model="eVito", battery_capacity_kwh=90, battery_level=60, consumption_kwh_per_km=0.25, cargo_capacity_kg=800)
        vehicle = ElectricVan.from_dict(data)
        self.assertIsInstance(vehicle, ElectricVan)
        self.assertEqual(vehicle.cargo_capacity_kg, 800)

    # Oluşturulan araç sayacı her üretimde artar
    def test_created_count_increases(self):
        before = VehicleBase.get_created_count()
        make_car()
        make_van()
        self.assertEqual(VehicleBase.get_created_count(), before + 2)

    # str çıktısı tür, plaka, batarya ve durumu içerir
    def test_str_contains_main_info(self):
        text = str(make_car())
        self.assertIn("ElectricCar", text)
        self.assertIn("06 ABC 123", text)
        self.assertIn("%80", text)
        self.assertIn("available", text)

    # Kimlik ve model sonradan değiştirilemez
    def test_id_and_model_are_read_only(self):
        car = make_car()
        with self.assertRaises(AttributeError):
            car.vehicle_id = 99
        with self.assertRaises(AttributeError):
            car.model = "Başka"


class TestVehicleValidation(unittest.TestCase):
    # Batarya seviyesi 0 ile 100 dışında olamaz
    def test_invalid_battery_level_rejected(self):
        for value in (-1, 101, 150, -0.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    make_car(battery_level=value)

    # Sayı olmayan batarya seviyesi reddedilir
    def test_non_numeric_battery_level_rejected(self):
        for value in ("50", None, [50]):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    make_car(battery_level=value)

    # Sınır değerleri kabul edilir
    def test_battery_level_boundaries_accepted(self):
        self.assertEqual(make_car(battery_level=0).battery_level, 0)
        self.assertEqual(make_car(battery_level=100).battery_level, 100)

    # Oluşturulduktan sonra setter da geçersiz değeri reddeder
    def test_setter_rejects_invalid_battery_level(self):
        car = make_car()
        with self.assertRaises(ValueError):
            car.battery_level = 120
        self.assertEqual(car.battery_level, 80)

    # Geçersiz kapasite reddedilir
    def test_invalid_capacity_rejected(self):
        for value in (0, -10, "88", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    make_car(battery_capacity_kwh=value)

    # Geçersiz tüketim reddedilir
    def test_invalid_consumption_rejected(self):
        for value in (0, -0.1, "0.2", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    make_car(consumption_kwh_per_km=value)

    # Boş ya da metin olmayan plaka reddedilir
    def test_invalid_plate_rejected(self):
        for value in ("", "   ", None, 123):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    make_car(plate=value)

    # Durum VehicleStatus dışında bir değer olamaz
    def test_invalid_status_type_rejected(self):
        with self.assertRaises(TypeError):
            make_car(status="available")

    # Geçersiz koltuk sayısı reddedilir
    def test_invalid_seat_count_rejected(self):
        for value in (0, -1, 2.5, "5"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    make_car(seat_count=value)

    # Geçersiz yük kapasitesi reddedilir
    def test_invalid_cargo_capacity_rejected(self):
        for value in (0, -50, "1000"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    make_van(cargo_capacity_kg=value)

    # Geçersiz yolcu kapasitesi reddedilir
    def test_invalid_passenger_capacity_rejected(self):
        for value in (0, -3, 12.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    make_minibus(passenger_capacity=value)

    # Yüzde kontrolü statik metodu doğru çalışır
    def test_is_valid_percentage(self):
        self.assertTrue(VehicleBase.is_valid_percentage(0))
        self.assertTrue(VehicleBase.is_valid_percentage(55.5))
        self.assertTrue(VehicleBase.is_valid_percentage(100))
        self.assertFalse(VehicleBase.is_valid_percentage(101))
        self.assertFalse(VehicleBase.is_valid_percentage("50"))


class TestPolymorphism(unittest.TestCase):
    # Otomobil menzili tüketimden hesaplanır
    def test_car_range(self):
        self.assertEqual(make_car().estimate_range_km(), 391.1)

    # Van yük nedeniyle daha kısa menzil verir
    def test_van_range_includes_load_factor(self):
        self.assertEqual(make_van().estimate_range_km(), 187.8)

    # Minibüs yolcu nedeniyle daha kısa menzil verir
    def test_minibus_range_includes_passenger_factor(self):
        self.assertEqual(make_minibus().estimate_range_km(), 85.5)

    # Aynı çağrı her türde farklı sonuç üretir
    def test_same_call_gives_different_results(self):
        results = [vehicle.estimate_range_km() for vehicle in (make_car(), make_van(), make_minibus())]
        self.assertEqual(len(set(results)), 3)

    # Tür adı her alt sınıfta kendine özgüdür
    def test_vehicle_type_is_overridden(self):
        names = [vehicle.vehicle_type() for vehicle in (make_car(), make_van(), make_minibus())]
        self.assertEqual(names, ["ElectricCar", "ElectricVan", "ElectricMinibus"])

    # Boş batarya sıfır menzil verir
    def test_empty_battery_gives_zero_range(self):
        self.assertEqual(make_car(battery_level=0).estimate_range_km(), 0)

    # Kalan enerji kapasite ve seviyeden hesaplanır
    def test_remaining_energy(self):
        self.assertEqual(make_car(battery_capacity_kwh=100, battery_level=40).remaining_energy_kwh(), 40)

    # Menzil statik metodu enerjiyi tüketime böler
    def test_calculate_range_static(self):
        self.assertEqual(VehicleBase.calculate_range(50, 0.25), 200.0)

    # Düşük batarya kontrolü eşiğe göre çalışır
    def test_needs_charge(self):
        self.assertTrue(make_car(battery_level=10).needs_charge())
        self.assertFalse(make_car(battery_level=80).needs_charge())
        self.assertTrue(make_car(battery_level=40).needs_charge(50))

    # Müsaitlik sadece available durumunda doğrudur
    def test_is_available(self):
        self.assertTrue(make_car().is_available())
        self.assertFalse(make_car(status=VehicleStatus.MAINTENANCE).is_available())


class TestRepository(unittest.TestCase):
    def setUp(self):
        self.repository = VehicleRepository()
        self.car = make_car()
        self.van = make_van(status=VehicleStatus.ON_TRIP)
        self.minibus = make_minibus()
        for vehicle in (self.car, self.van, self.minibus):
            self.repository.add(vehicle)

    # Eklenen kayıtlar sayılır ve id ile bulunur
    def test_add_and_find_by_id(self):
        self.assertEqual(len(self.repository), 3)
        self.assertIs(self.repository.find_by_id(2), self.van)

    # Aynı id ikinci kez eklenemez
    def test_duplicate_id_rejected(self):
        with self.assertRaises(ValueError):
            self.repository.add(make_car(plate="06 ZZ 99"))

    # Araç olmayan nesne eklenemez
    def test_non_vehicle_rejected(self):
        with self.assertRaises(TypeError):
            self.repository.add("araç")

    # Silinen kayıt artık bulunamaz
    def test_remove(self):
        self.repository.remove(1)
        self.assertEqual(len(self.repository), 2)
        with self.assertRaises(VehicleNotFoundError):
            self.repository.find_by_id(1)

    # Olmayan kayıt silinemez
    def test_remove_missing_raises(self):
        with self.assertRaises(VehicleNotFoundError):
            self.repository.remove(99)

    # Olmayan id bulunamaz
    def test_find_missing_raises(self):
        with self.assertRaises(VehicleNotFoundError):
            self.repository.find_by_id(99)

    # Duruma göre filtreleme doğru araçları verir
    def test_filter_by_status(self):
        self.assertEqual(self.repository.filter_by_status(VehicleStatus.ON_TRIP), [self.van])
        self.assertEqual(len(self.repository.filter_by_status(VehicleStatus.AVAILABLE)), 2)
        self.assertEqual(self.repository.filter_by_status(VehicleStatus.CHARGING), [])

    # Geçersiz durum filtresi hata verir
    def test_filter_by_invalid_status_raises(self):
        with self.assertRaises(TypeError):
            self.repository.filter_by_status("available")

    # Türe göre filtreleme doğru araçları verir
    def test_filter_by_type(self):
        self.assertEqual(self.repository.filter_by_type(ElectricMinibus), [self.minibus])
        self.assertEqual(len(self.repository.filter_by_type(VehicleBase)), 3)

    # Geçersiz tür filtresi hata verir
    def test_filter_by_invalid_type_raises(self):
        with self.assertRaises(TypeError):
            self.repository.filter_by_type(int)
        with self.assertRaises(TypeError):
            self.repository.filter_by_type("ElectricCar")

    # get_all kopya liste döndürür, dışarıdan değişiklik kaydı bozmaz
    def test_get_all_returns_copy(self):
        self.repository.get_all().clear()
        self.assertEqual(len(self.repository), 3)


class TestVehicleService(unittest.TestCase):
    def setUp(self):
        self.service = VehicleService(VehicleRepository())
        self.car = self.service.add_vehicle(make_car(battery_level=15))
        self.van = self.service.add_vehicle(make_van(battery_level=60))
        self.minibus = self.service.add_vehicle(make_minibus(battery_level=8))

    # Servis repository olmadan kurulamaz
    def test_service_requires_repository(self):
        with self.assertRaises(TypeError):
            VehicleService([])

    # Aynı plaka boşluk ve harf farkıyla bile eklenemez
    def test_duplicate_plate_rejected(self):
        with self.assertRaises(ValueError):
            self.service.add_vehicle(make_car(vehicle_id=10, plate="06abc123"))

    # Güncelleme izin verilen alanları değiştirir
    def test_update_vehicle(self):
        self.service.update_vehicle(1, battery_level=70, plate="06 NEW 06")
        self.assertEqual(self.car.battery_level, 70)
        self.assertEqual(self.car.plate, "06 NEW 06")

    # Güncelleme geçersiz değeri setter üzerinden reddeder
    def test_update_invalid_value_rejected(self):
        with self.assertRaises(ValueError):
            self.service.update_vehicle(1, battery_level=150)
        self.assertEqual(self.car.battery_level, 15)

    # İzin verilmeyen alan güncellenemez
    def test_update_unknown_field_rejected(self):
        with self.assertRaises(ValueError):
            self.service.update_vehicle(1, model="Başka")

    # Başka aracın plakası verilemez, kendi plakası verilebilir
    def test_update_plate_conflict(self):
        with self.assertRaises(ValueError):
            self.service.update_vehicle(1, plate="34xyz34")
        self.service.update_vehicle(1, plate="06abc123")

    # Olmayan araç güncellenemez
    def test_update_missing_vehicle_raises(self):
        with self.assertRaises(VehicleNotFoundError):
            self.service.update_vehicle(99, battery_level=50)

    # Durum değişikliği uygulanır
    def test_change_status(self):
        self.service.change_status(1, VehicleStatus.CHARGING)
        self.assertEqual(self.car.status, VehicleStatus.CHARGING)

    # Aynı duruma geçiş reddedilir
    def test_change_to_same_status_rejected(self):
        with self.assertRaises(ValueError):
            self.service.change_status(1, VehicleStatus.AVAILABLE)

    # Bakımdaki araç önce müsait olmadan sefere ya da şarja geçemez
    def test_maintenance_transition_rules(self):
        self.service.change_status(1, VehicleStatus.MAINTENANCE)
        for target in (VehicleStatus.ON_TRIP, VehicleStatus.CHARGING):
            with self.subTest(target=target):
                with self.assertRaises(ValueError):
                    self.service.change_status(1, target)
        self.service.change_status(1, VehicleStatus.AVAILABLE)
        self.assertEqual(self.car.status, VehicleStatus.AVAILABLE)

    # Geçersiz durum tipi ve olmayan araç hata verir
    def test_change_status_invalid_input(self):
        with self.assertRaises(TypeError):
            self.service.change_status(1, "charging")
        with self.assertRaises(VehicleNotFoundError):
            self.service.change_status(99, VehicleStatus.CHARGING)

    # Plakayla arama boşluk ve harf farkını yok sayar
    def test_find_by_plate(self):
        self.assertIs(self.service.find_by_plate(" 34 xyz 34 "), self.van)
        with self.assertRaises(VehicleNotFoundError):
            self.service.find_by_plate("00 AA 00")

    # Duruma ve türe göre listeleme repository filtrelerini kullanır
    def test_list_by_status_and_type(self):
        self.service.change_status(2, VehicleStatus.ON_TRIP)
        self.assertEqual(self.service.list_by_status(VehicleStatus.ON_TRIP), [self.van])
        self.assertEqual(self.service.list_by_type(ElectricCar), [self.car])

    # Düşük bataryalı araçlar en düşükten başlayarak gelir
    def test_list_low_battery_sorted(self):
        self.assertEqual(self.service.list_low_battery(20), [self.minibus, self.car])
        self.assertEqual(self.service.list_low_battery(5), [])

    # Geçersiz eşik değeri reddedilir
    def test_list_low_battery_invalid_threshold(self):
        for value in (-1, 101, "20"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.service.list_low_battery(value)

    # Silinen araç listelerde görünmez
    def test_remove_vehicle(self):
        self.service.remove_vehicle(3)
        self.assertEqual(self.service.list_low_battery(20), [self.car])
        with self.assertRaises(VehicleNotFoundError):
            self.service.remove_vehicle(3)


class TestScooter(unittest.TestCase):
    # Scooter alanları doğru atanır
    def test_scooter_creation(self):
        scooter = make_scooter()
        self.assertEqual(scooter.max_speed_kmh, 45)
        self.assertEqual(scooter.vehicle_type(), "ElectricScooter")
        self.assertEqual(scooter.capacity_summary(), "azami 45 km/s")

    # Geçersiz azami hız reddedilir
    def test_invalid_max_speed_rejected(self):
        for value in (0, -5, 101, "40", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    make_scooter(max_speed_kmh=value)

    # Hızlı scooter %20 fazla tüketir, yavaş olan tüketmez
    def test_fast_scooter_consumes_more(self):
        self.assertAlmostEqual(make_scooter(max_speed_kmh=45).effective_consumption(), 0.024)
        self.assertEqual(make_scooter(max_speed_kmh=20).effective_consumption(), 0.02)

    # Hızlı scooter yavaş olana göre daha kısa menzil verir
    def test_fast_scooter_has_shorter_range(self):
        self.assertLess(make_scooter(max_speed_kmh=45).estimate_range_km(), make_scooter(max_speed_kmh=20).estimate_range_km())


class TestTripBattery(unittest.TestCase):
    # Tüketim alt sınıfa göre farklı hesaplanır
    def test_effective_consumption_per_type(self):
        self.assertEqual(make_car().effective_consumption(), 0.18)
        self.assertAlmostEqual(make_van().effective_consumption(), 0.2875)
        self.assertAlmostEqual(make_minibus().effective_consumption(), 1.17)

    # Kapasite özeti her türde kendi bilgisini yazar
    def test_capacity_summary_per_type(self):
        self.assertEqual(make_car().capacity_summary(), "5 koltuk")
        self.assertEqual(make_van().capacity_summary(), "1000 kg yük")
        self.assertEqual(make_minibus().capacity_summary(), "25 yolcu")

    # Menzil içindeki mesafe yapılabilir, dışındaki yapılamaz
    def test_can_travel(self):
        car = make_car()
        self.assertTrue(car.can_travel(100))
        self.assertTrue(car.can_travel(391.1))
        self.assertFalse(car.can_travel(500))

    # Geçersiz mesafe reddedilir
    def test_invalid_distance_rejected(self):
        for value in (0, -10, "100", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    make_car().can_travel(value)

    # Sefer sonrası batarya mesafeye göre düşer
    def test_consume_battery(self):
        car = make_car(battery_capacity_kwh=100, battery_level=80, consumption_kwh_per_km=0.2)
        self.assertEqual(car.consume_battery(100), 60)
        self.assertEqual(car.battery_level, 60)

    # Aynı mesafe daha ağır araçta bataryayı daha çok düşürür
    def test_heavier_vehicle_drains_more(self):
        car = make_car(battery_capacity_kwh=100, battery_level=100, consumption_kwh_per_km=0.2)
        van = make_van(battery_capacity_kwh=100, battery_level=100, consumption_kwh_per_km=0.2)
        self.assertLess(van.consume_battery(100), car.consume_battery(100))

    # Yetersiz bataryayla sefer yapılamaz ve seviye değişmez
    def test_consume_battery_insufficient(self):
        car = make_car()
        with self.assertRaises(ValueError):
            car.consume_battery(1000)
        self.assertEqual(car.battery_level, 80)

    # Şarj hedef seviyeye çıkarır
    def test_charge_to(self):
        car = make_car(battery_level=20)
        car.charge_to(90)
        self.assertEqual(car.battery_level, 90)

    # Hedef seviye mevcudun altında ya da aralık dışında olamaz
    def test_charge_to_invalid_target(self):
        car = make_car(battery_level=50)
        for value in (30, 101, -1, "90"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    car.charge_to(value)


class TestSerialization(unittest.TestCase):
    # to_dict tür ve alt sınıf alanlarını içerir
    def test_to_dict_contains_type_specific_fields(self):
        self.assertEqual(make_car().to_dict()["seat_count"], 5)
        self.assertEqual(make_van().to_dict()["cargo_capacity_kg"], 1000)
        self.assertEqual(make_minibus().to_dict()["passenger_capacity"], 25)
        self.assertEqual(make_scooter().to_dict()["max_speed_kmh"], 45)
        self.assertEqual(make_car().to_dict()["type"], "ElectricCar")

    # Durum JSON'a metin olarak yazılır
    def test_to_dict_status_is_text(self):
        self.assertEqual(make_car(status=VehicleStatus.CHARGING).to_dict()["status"], "charging")

    # to_dict ve from_dict gidiş dönüşte aynı aracı verir
    def test_round_trip(self):
        for vehicle in (make_car(), make_van(), make_minibus(), make_scooter()):
            with self.subTest(vehicle=vehicle.vehicle_type()):
                copy = type(vehicle).from_dict(vehicle.to_dict())
                self.assertEqual(copy.to_dict(), vehicle.to_dict())

    # Geçersiz durum metni reddedilir
    def test_from_dict_invalid_status(self):
        data = make_car().to_dict()
        data["status"] = "uçuyor"
        with self.assertRaises(ValueError):
            ElectricCar.from_dict(data)


class TestRepositoryExtras(unittest.TestCase):
    def setUp(self):
        self.repository = VehicleRepository()
        self.repository.add_many([make_car(battery_level=10), make_van(battery_level=50), make_minibus(battery_level=90)])

    # exists kayıtlı id için doğru döner
    def test_exists(self):
        self.assertTrue(self.repository.exists(1))
        self.assertFalse(self.repository.exists(99))

    # add_many tüm araçları ekler
    def test_add_many(self):
        self.assertEqual(len(self.repository), 3)

    # Batarya aralığı filtresi uçları dahil eder
    def test_filter_by_battery_range(self):
        self.assertEqual(len(self.repository.filter_by_battery_range(10, 50)), 2)
        self.assertEqual(self.repository.filter_by_battery_range(95, 100), [])

    # Geçersiz aralık reddedilir
    def test_filter_by_battery_range_invalid(self):
        for minimum, maximum in ((-1, 50), (60, 50), (0, 101), ("a", 50)):
            with self.subTest(minimum=minimum, maximum=maximum):
                with self.assertRaises(ValueError):
                    self.repository.filter_by_battery_range(minimum, maximum)

    # Durum sayımı tüm durumları sıfır dahil gösterir
    def test_count_by_status(self):
        self.assertEqual(self.repository.count_by_status(), {"available": 3, "on_trip": 0, "charging": 0, "maintenance": 0})

    # Tür sayımı her türü sayar
    def test_count_by_type(self):
        self.repository.add(make_car(vehicle_id=8, plate="06 K 08"))
        self.assertEqual(self.repository.count_by_type(), {"ElectricCar": 2, "ElectricVan": 1, "ElectricMinibus": 1})


class TestServiceExtras(unittest.TestCase):
    def setUp(self):
        self.service = VehicleService(VehicleRepository())
        self.car = self.service.add_vehicle(make_car(battery_level=80))
        self.van = self.service.add_vehicle(make_van(battery_level=60))
        self.minibus = self.service.add_vehicle(make_minibus(battery_level=50))

    # Müsait ve bataryası yeten araç sefere uygundur
    def test_trip_eligibility(self):
        self.assertTrue(self.service.check_trip_eligibility(1, 100))
        self.assertFalse(self.service.check_trip_eligibility(1, 1000))

    # Müsait olmayan araç menzili yetse bile sefere uygun değildir
    def test_trip_eligibility_requires_available(self):
        self.service.change_status(1, VehicleStatus.ON_TRIP)
        self.assertFalse(self.service.check_trip_eligibility(1, 10))

    # Olmayan araç için uygunluk sorgusu hata verir
    def test_trip_eligibility_missing_vehicle(self):
        with self.assertRaises(VehicleNotFoundError):
            self.service.check_trip_eligibility(99, 10)

    # Servis üzerinden batarya düşürülür
    def test_service_consume_battery(self):
        before = self.car.battery_level
        self.service.consume_battery(1, 100)
        self.assertLess(self.car.battery_level, before)

    # Servis üzerinden şarj edilir
    def test_service_charge_vehicle(self):
        self.service.charge_vehicle(2, 95)
        self.assertEqual(self.van.battery_level, 95)

    # Bakıma alınan araç kullanılamaz olur
    def test_send_to_maintenance(self):
        self.service.send_to_maintenance(1)
        self.assertEqual(self.car.status, VehicleStatus.MAINTENANCE)
        self.assertFalse(self.service.check_trip_eligibility(1, 10))

    # Menzile göre sıralama azalan ve artan çalışır
    def test_list_sorted_by_range(self):
        self.assertEqual(self.service.list_sorted_by_range(), [self.car, self.van, self.minibus])
        self.assertEqual(self.service.list_sorted_by_range(descending=False), [self.minibus, self.van, self.car])

    # Filo özeti toplam, ortalama ve sayımları verir
    def test_fleet_summary(self):
        summary = self.service.fleet_summary()
        self.assertEqual(summary["total"], 3)
        self.assertAlmostEqual(summary["average_battery"], 63.3)
        self.assertEqual(summary["by_status"]["available"], 3)
        self.assertEqual(summary["by_type"]["ElectricVan"], 1)

    # Boş filo özeti sıfır değerler verir
    def test_fleet_summary_empty(self):
        summary = VehicleService(VehicleRepository()).fleet_summary()
        self.assertEqual(summary["total"], 0)
        self.assertEqual(summary["average_battery"], 0)
        self.assertEqual(summary["total_remaining_kwh"], 0)


class TestJsonStorage(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "fleet.json")
        self.repository = VehicleRepository()
        self.repository.add_many([make_car(), make_van(), make_minibus(), make_scooter()])

    def tearDown(self):
        self.folder.cleanup()

    # Boş ya da metin olmayan dosya yolu reddedilir
    def test_invalid_path_rejected(self):
        for value in ("", "  ", None, 5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    VehicleJsonStorage(value)

    # Kaydedilen dosya geçerli JSON listesidir
    def test_save_writes_json_list(self):
        self.assertEqual(VehicleJsonStorage(self.path).save(self.repository), 4)
        with open(self.path, encoding="utf-8") as file:
            self.assertEqual(len(json.load(file)), 4)

    # Kaydet ve yükle gidiş dönüşte aynı araçları verir
    def test_save_and_load_round_trip(self):
        storage = VehicleJsonStorage(self.path)
        storage.save(self.repository)
        loaded = storage.load()
        self.assertEqual([v.to_dict() for v in loaded.get_all()], [v.to_dict() for v in self.repository.get_all()])
        self.assertIsInstance(loaded.find_by_id(4), ElectricScooter)

    # Olmayan dosya yüklenemez
    def test_load_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            VehicleJsonStorage(self.path).load()

    # Bozuk JSON hata verir
    def test_load_broken_json(self):
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("{bozuk")
        with self.assertRaises(ValueError):
            VehicleJsonStorage(self.path).load()

    # Liste olmayan içerik reddedilir
    def test_load_non_list_content(self):
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump({"type": "ElectricCar"}, file)
        with self.assertRaises(ValueError):
            VehicleJsonStorage(self.path).load()

    # Bilinmeyen tür ve sözlük olmayan kayıt reddedilir
    def test_build_vehicle_invalid_records(self):
        with self.assertRaises(ValueError):
            VehicleJsonStorage.build_vehicle({"type": "ElectricRocket"})
        with self.assertRaises(ValueError):
            VehicleJsonStorage.build_vehicle("kayıt")


class TestExtraRules(unittest.TestCase):
    def setUp(self):
        self.service = VehicleService(VehicleRepository())
        self.car = self.service.add_vehicle(make_car(battery_level=80))
        self.van = self.service.add_vehicle(make_van(battery_level=60))
        self.minibus = self.service.add_vehicle(make_minibus(battery_level=50))

    # Plaka tekrarı özel hata türüyle bildirilir
    def test_duplicate_plate_error_type(self):
        with self.assertRaises(DuplicatePlateError):
            self.service.add_vehicle(make_car(vehicle_id=10))
        with self.assertRaises(DuplicatePlateError):
            self.service.update_vehicle(1, plate="34 XYZ 34")

    # Kurala aykırı durum geçişi özel hata türüyle bildirilir
    def test_invalid_transition_error_type(self):
        with self.assertRaises(InvalidStatusTransitionError):
            self.service.change_status(1, VehicleStatus.AVAILABLE)

    # Yetersiz batarya özel hata türüyle bildirilir
    def test_insufficient_battery_error_type(self):
        with self.assertRaises(InsufficientBatteryError):
            self.service.consume_battery(1, 5000)

    # Özel hatalar ValueError'dan türediği için genel yakalamayla da yakalanır
    def test_custom_errors_are_value_errors(self):
        for error in (DuplicatePlateError, InvalidStatusTransitionError, InsufficientBatteryError):
            self.assertTrue(issubclass(error, ValueError))

    # Sefer sonu seviye tahmini aracı değiştirmez
    def test_level_after_trip_does_not_change_vehicle(self):
        projected = self.car.level_after_trip(100)
        self.assertLess(projected, 80)
        self.assertEqual(self.car.battery_level, 80)

    # Çok uzun mesafede tahmini seviye sıfırın altına düşmez
    def test_level_after_trip_never_negative(self):
        self.assertEqual(make_car(battery_level=1).level_after_trip(1000), 0)

    # Önerilen araçlar sefer sonunda en çok bataryası kalandan başlar
    def test_suggest_vehicles(self):
        self.assertEqual(self.service.suggest_vehicles(50), [self.car, self.van, self.minibus])

    # Menzili yetmeyen ve müsait olmayan araç önerilmez
    def test_suggest_vehicles_excludes_unfit(self):
        self.service.change_status(1, VehicleStatus.ON_TRIP)
        self.assertEqual(self.service.suggest_vehicles(100), [self.van])
        self.assertEqual(self.service.suggest_vehicles(5000), [])

    # Türe göre ortalama batarya hesaplanır
    def test_average_battery_by_type(self):
        self.service.add_vehicle(make_car(vehicle_id=11, plate="06 K 11", battery_level=40))
        self.assertEqual(self.service.average_battery_by_type(), {"ElectricCar": 60.0, "ElectricVan": 60.0, "ElectricMinibus": 50.0})

    # Arama model ve plakada büyük küçük harf fark etmeksizin çalışır
    def test_search(self):
        self.assertEqual(self.service.search("TOGG"), [self.car])
        self.assertEqual(self.service.search("bus"), [self.minibus])
        self.assertEqual(self.service.search("yokboyle"), [])

    # Boş arama metni reddedilir
    def test_search_invalid_text(self):
        for value in ("", "  ", None, 5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.service.search(value)


class TestMaintenanceAndReadiness(unittest.TestCase):
    def setUp(self):
        self.service = VehicleService(VehicleRepository())
        self.car = self.service.add_vehicle(make_car(battery_level=80))
        self.van = self.service.add_vehicle(make_van(battery_level=10))
        self.minibus = self.service.add_vehicle(make_minibus(battery_level=50))

    # Bakımdan çıkan araç tekrar müsait olur
    def test_release_from_maintenance(self):
        self.service.send_to_maintenance(1)
        self.service.release_from_maintenance(1)
        self.assertTrue(self.car.is_available())

    # Bakımda olmayan araç için serbest bırakma reddedilir
    def test_release_requires_maintenance_transition(self):
        with self.assertRaises(InvalidStatusTransitionError):
            self.service.release_from_maintenance(1)

    # Sefere hazır araçlar müsait ve bataryası yeterli olanlardır
    def test_list_ready_for_trip(self):
        self.assertEqual(self.service.list_ready_for_trip(), [self.car, self.minibus])
        self.service.send_to_maintenance(1)
        self.assertEqual(self.service.list_ready_for_trip(), [self.minibus])
        self.assertEqual(self.service.list_ready_for_trip(min_battery=60), [])

    # Her araç türünün str çıktısı kendi kapasite bilgisini içerir
    def test_str_has_capacity_for_each_type(self):
        expected = {"5 koltuk": make_car(), "1000 kg yük": make_van(), "25 yolcu": make_minibus(), "azami 45 km/s": make_scooter()}
        for summary, vehicle in expected.items():
            with self.subTest(summary=summary):
                self.assertIn(summary, str(vehicle))

    # Her durum değeri araca atanabilir
    def test_every_status_can_be_assigned(self):
        car = make_car()
        for status in VehicleStatus:
            with self.subTest(status=status):
                car.status = status
                self.assertEqual(car.status, status)


class TestRepositoryRemoveMany(unittest.TestCase):
    def setUp(self):
        self.repository = VehicleRepository()
        self.repository.add_many([make_car(), make_van(), make_minibus()])

    # Verilen tüm id'ler silinir
    def test_remove_many(self):
        self.repository.remove_many([1, 3])
        self.assertEqual([vehicle.vehicle_id for vehicle in self.repository.get_all()], [2])

    # Biri bile yoksa hiçbir kayıt silinmez
    def test_remove_many_is_all_or_nothing(self):
        with self.assertRaises(VehicleNotFoundError):
            self.repository.remove_many([1, 99])
        self.assertEqual(len(self.repository), 3)


class TestDemo(unittest.TestCase):
    # Demo senaryosu hata vermeden çalışır ve beklenen başlıkları yazar
    def test_demo_runs(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            run_demo()
        self.assertIn("Çok biçimlilik", output.getvalue())
        self.assertIn("JSON dosyasına", output.getvalue())

    # try_action hatayı yakalayıp yazdırır, programı durdurmaz
    def test_try_action_catches_errors(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            try_action("Deneme", lambda: make_car(battery_level=500))
        self.assertIn("ValueError", output.getvalue())

    # try_action hata olmazsa hiçbir şey yazdırmaz
    def test_try_action_silent_without_error(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            try_action("Deneme", lambda: make_car())
        self.assertEqual(output.getvalue(), "")


class TestEdgeCases(unittest.TestCase):
    def setUp(self):
        self.service = VehicleService(VehicleRepository())
        self.car = self.service.add_vehicle(make_car(battery_level=70))

    # Birden fazla alan tek çağrıda güncellenebilir
    def test_update_multiple_fields_at_once(self):
        self.service.update_vehicle(1, battery_level=55, battery_capacity_kwh=95, consumption_kwh_per_km=0.2)
        self.assertEqual((self.car.battery_level, self.car.battery_capacity_kwh, self.car.consumption_kwh_per_km), (55, 95, 0.2))

    # Hiç alan verilmeden güncelleme aracı değiştirmez
    def test_update_without_changes(self):
        self.assertIs(self.service.update_vehicle(1), self.car)
        self.assertEqual(self.car.battery_level, 70)

    # Eklenen araç servisten aynı nesne olarak döner
    def test_add_vehicle_returns_same_object(self):
        van = make_van()
        self.assertIs(self.service.add_vehicle(van), van)

    # Servis türüne göre listelemede üst sınıf tüm araçları verir
    def test_list_by_base_type_returns_all(self):
        self.service.add_vehicle(make_van())
        self.assertEqual(len(self.service.list_by_type(VehicleBase)), 2)

    # Yüzde sınırındaki eşik değerleri kabul edilir
    def test_low_battery_threshold_boundaries(self):
        self.assertEqual(self.service.list_low_battery(0), [])
        self.assertEqual(self.service.list_low_battery(100), [self.car])

    # Sınır değerde batarya düşük sayılmaz
    def test_needs_charge_is_strict_at_threshold(self):
        self.assertFalse(make_car(battery_level=20).needs_charge(20))
        self.assertTrue(make_car(battery_level=19.9).needs_charge(20))

    # Scooter sözlükten durum metniyle de üretilebilir
    def test_scooter_from_dict_with_text_status(self):
        data = make_scooter().to_dict()
        data["status"] = "charging"
        self.assertEqual(ElectricScooter.from_dict(data).status, VehicleStatus.CHARGING)

    # Türkçe karakterler JSON dosyasında bozulmadan saklanır
    def test_json_keeps_turkish_characters(self):
        with tempfile.TemporaryDirectory() as folder:
            storage = VehicleJsonStorage(os.path.join(folder, "fleet.json"))
            repository = VehicleRepository()
            repository.add(make_car(model="Çiçek Şişli"))
            storage.save(repository)
            self.assertEqual(storage.load().find_by_id(1).model, "Çiçek Şişli")

    # Dosya yolu özelliği verilen yolu döndürür
    def test_storage_file_path_property(self):
        self.assertEqual(VehicleJsonStorage("a.json").file_path, "a.json")

    # Eksik alanlı kayıt yüklenirken hata verir
    def test_build_vehicle_missing_field(self):
        with self.assertRaises(TypeError):
            VehicleJsonStorage.build_vehicle({"type": "ElectricCar", "vehicle_id": 1})


if __name__ == "__main__":
    unittest.main()
