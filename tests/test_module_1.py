import unittest

from app.modules.module_1.base import VehicleBase, VehicleStatus
from app.modules.module_1.implementations import ElectricCar, ElectricMinibus, ElectricVan, VehicleService
from app.modules.module_1.repository import VehicleNotFoundError, VehicleRepository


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


if __name__ == "__main__":
    unittest.main()
