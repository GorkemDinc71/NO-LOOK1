from .base import TripBase, InvalidTripError
from .repository import TripRepository

# Teslimat seferi: durak sayısı tüketimi artırır
class DeliveryTrip(TripBase):
    PERCENT_PER_KM = 0.20
    PERCENT_PER_STOP = 0.5

    # Teslimat sayısını ekler
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, delivery_count, status="planned"):
        super().__init__(trip_id, vehicle_id, driver_name, distance_km, trip_date, status)
        self._delivery_count = 0
        self.delivery_count = delivery_count

    # Teslimat sayısı
    @property
    def delivery_count(self):
        return self._delivery_count

    # Teslimat sayısı negatif olamaz
    @delivery_count.setter
    def delivery_count(self, value):
        if not isinstance(value, int) or value < 0:
            raise InvalidTripError("Teslimat sayısı negatif olamaz.")
        self._delivery_count = value

    # Mesafe ve durak sayısına göre tüketim hesaplar
    def calculate_battery_usage(self):
        return self._distance_km * self.PERCENT_PER_KM + self._delivery_count * self.PERCENT_PER_STOP

    # Tür adını döndürür
    def get_trip_type(self):
        return "Delivery"


# Yolcu seferi: yolcu sayısı tüketimi artırır
class PassengerTrip(TripBase):
    PERCENT_PER_KM = 0.25
    PERCENT_PER_PASSENGER = 0.1

    # Yolcu sayısını ekler
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, passenger_count, status="planned"):
        super().__init__(trip_id, vehicle_id, driver_name, distance_km, trip_date, status)
        self._passenger_count = 0
        self.passenger_count = passenger_count

    # Yolcu sayısı
    @property
    def passenger_count(self):
        return self._passenger_count

    # Yolcu sayısı negatif olamaz
    @passenger_count.setter
    def passenger_count(self, value):
        if not isinstance(value, int) or value < 0:
            raise InvalidTripError("Yolcu sayısı negatif olamaz.")
        self._passenger_count = value

    # Mesafe ve yolcu sayısına göre tüketim hesaplar
    def calculate_battery_usage(self):
        return self._distance_km * self.PERCENT_PER_KM + self._passenger_count * self.PERCENT_PER_PASSENGER

    # Tür adını döndürür
    def get_trip_type(self):
        return "Passenger"


# Servis seferi: sadece mesafeye bağlı sabit tüketim
class ServiceTrip(TripBase):
    PERCENT_PER_KM = 0.18

    # Hizmet bölgesini ekler
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, service_area, status="planned"):
        super().__init__(trip_id, vehicle_id, driver_name, distance_km, trip_date, status)
        self.service_area = service_area

    # Mesafeye göre tüketim hesaplar
    def calculate_battery_usage(self):
        return self._distance_km * self.PERCENT_PER_KM

    # Tür adını döndürür
    def get_trip_type(self):
        return "Service"


# Gece seferi: gece koşullarında tüketim %20 artar
class NightTrip(TripBase):
    PERCENT_PER_KM = 0.20
    NIGHT_MULTIPLIER = 1.2

    # Sefer başlangıç saatini ekler
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, start_hour, status="planned"):
        super().__init__(trip_id, vehicle_id, driver_name, distance_km, trip_date, status)
        self._start_hour = 0
        self.start_hour = start_hour

    # Seferin başlangıç saati
    @property
    def start_hour(self):
        return self._start_hour

    # Saat 0-23 aralığında olmalı
    @start_hour.setter
    def start_hour(self, value):
        if not isinstance(value, int) or not 0 <= value <= 23:
            raise InvalidTripError("Başlangıç saati 0-23 arasında olmalı.")
        self._start_hour = value

    # Gece çarpanıyla tüketim hesaplar
    def calculate_battery_usage(self):
        return self._distance_km * self.PERCENT_PER_KM * self.NIGHT_MULTIPLIER

    # Tür adını döndürür
    def get_trip_type(self):
        return "Night"


# Acil sefer: öncelik seviyesi tüketimi artırır
class EmergencyTrip(TripBase):
    PERCENT_PER_KM = 0.22
    PERCENT_PER_PRIORITY = 0.5

    # Öncelik seviyesini ekler
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, priority, status="planned"):
        super().__init__(trip_id, vehicle_id, driver_name, distance_km, trip_date, status)
        self._priority = 1
        self.priority = priority

    # Acil sefer öncelik seviyesi
    @property
    def priority(self):
        return self._priority

    # Öncelik 1-3 arasında olmalı
    @priority.setter
    def priority(self, value):
        if not isinstance(value, int) or not 1 <= value <= 3:
            raise InvalidTripError("Öncelik 1-3 arasında olmalı.")
        self._priority = value

    # Mesafe ve önceliğe göre tüketim hesaplar
    def calculate_battery_usage(self):
        return self._distance_km * self.PERCENT_PER_KM + self._priority * self.PERCENT_PER_PRIORITY

    # Tür adını döndürür
    def get_trip_type(self):
        return "Emergency"


# Uzun yol seferi: dinlenme durakları tüketimi artırır
class LongHaulTrip(TripBase):
    PERCENT_PER_KM = 0.19
    PERCENT_PER_STOP = 0.3

    # Dinlenme durağı sayısını ekler
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, rest_stops, status="planned"):
        super().__init__(trip_id, vehicle_id, driver_name, distance_km, trip_date, status)
        self._rest_stops = 0
        self.rest_stops = rest_stops

    # Dinlenme durağı sayısı
    @property
    def rest_stops(self):
        return self._rest_stops

    # Durak sayısı negatif olamaz
    @rest_stops.setter
    def rest_stops(self, value):
        if not isinstance(value, int) or value < 0:
            raise InvalidTripError("Durak sayısı negatif olamaz.")
        self._rest_stops = value

    # Mesafe ve duraklara göre tüketim hesaplar
    def calculate_battery_usage(self):
        return self._distance_km * self.PERCENT_PER_KM + self._rest_stops * self.PERCENT_PER_STOP

    # Tür adını döndürür
    def get_trip_type(self):
        return "LongHaul"


# Sefer iş kurallarını yöneten servis sınıfı
class TripService:
    LOW_BATTERY_THRESHOLD = 20

    # Servisi bir sefer deposuna bağlar
    def __init__(self, repository):
        self._repo = repository

    # Yeni boş depo ile servis üretir
    @classmethod
    def with_new_repository(cls):
        return cls(TripRepository())

    # Bataryanın düşük sayılıp sayılmadığını kontrol eder
    @staticmethod
    def needs_charging(battery_level, threshold=LOW_BATTERY_THRESHOLD):
        return battery_level < threshold

    # Durum sayılarını sözlük olarak döndürür
    @staticmethod
    def count_by_status(trips):
        counts = {status: 0 for status in TripBase.valid_statuses()}
        for trip in trips:
            counts[trip.status] += 1
        return counts

    # Id ile sefer getirir, yoksa hata verir
    def _get_or_raise(self, trip_id):
        trip = self._repo.get_by_id(trip_id)
        if trip is None:
            raise InvalidTripError(f"Sefer bulunamadı: {trip_id}")
        return trip

    # Yeni sefer oluşturup depoya kaydeder
    def create_trip(self, trip):
        self._repo.add(trip)
        return trip

    # Seferi başlatır
    def start_trip(self, trip_id):
        trip = self._get_or_raise(trip_id)
        trip.start()
        return trip

    # Seferi tamamlar
    def complete_trip(self, trip_id):
        trip = self._get_or_raise(trip_id)
        trip.complete()
        return trip

    # Seferi iptal eder
    def cancel_trip(self, trip_id):
        trip = self._get_or_raise(trip_id)
        trip.cancel()
        return trip

    # Seferin batarya tüketimini yüzde olarak verir
    def battery_usage(self, trip_id):
        return round(self._get_or_raise(trip_id).calculate_battery_usage(), 2)

    # Araç bataryası seferi karşılıyor mu kontrol eder
    def can_start(self, trip_id, battery_level):
        return battery_level >= self._get_or_raise(trip_id).calculate_battery_usage()

    # Sürücünün tüm seferlerini listeler
    def trips_by_driver(self, driver_name):
        return [t for t in self._repo.get_all() if t.driver_name == driver_name]

    # Sürücünün tamamlanan seferlerinin toplam km değerini verir
    def total_km_by_driver(self, driver_name):
        return sum(t.distance_km for t in self.trips_by_driver(driver_name) if t.status == "completed")

    # Tarih aralığı için sefer raporu üretir
    def trip_report(self, start_date, end_date):
        trips = self._repo.filter_by_date_range(start_date, end_date)
        return {
            "count": len(trips),
            "total_km": sum(t.distance_km for t in trips),
            "total_battery": round(sum(t.calculate_battery_usage() for t in trips), 2),
            "by_status": self.count_by_status(trips),
        }

    # En uzun mesafeli seferi döndürür
    def longest_trip(self):
        trips = self._repo.get_all()
        return max(trips, key=lambda t: t.distance_km) if trips else None

    # İptal edilen seferlerin yüzdesini hesaplar
    def cancellation_rate(self):
        total = self._repo.count()
        if total == 0:
            return 0.0
        return len(self._repo.filter_by_status("cancelled")) / total * 100

    # Araç bazında toplam batarya tüketimini verir
    def battery_usage_by_vehicle(self):
        usage = {}
        for trip in self._repo.get_all():
            usage[trip.vehicle_id] = usage.get(trip.vehicle_id, 0) + trip.calculate_battery_usage()
        return {vehicle: round(value, 2) for vehicle, value in usage.items()}


    # Batarya seviyesinin 0-100 aralığında olduğunu doğrular
    @staticmethod
    def validate_battery_level(battery_level):
        if not isinstance(battery_level, (int, float)) or not 0 <= battery_level <= 100:
            raise InvalidTripError("Batarya seviyesi 0-100 arasında olmalı.")

    # Seferin başlaması için durum ve batarya uygunluğunu doğrular
    def check_eligibility(self, trip_id, battery_level):
        self.validate_battery_level(battery_level)
        if self._get_or_raise(trip_id).status != "planned":
            raise InvalidTripError("Sefer başlatılmaya uygun değil.")
        if not self.can_start(trip_id, battery_level):
            raise InvalidTripError("Batarya seviyesi sefer için yetersiz.")
        return True

    # Seferi tamamlar, kalan bataryayı ve şarj ihtiyacını döndürür
    def finish_trip(self, trip_id, battery_level):
        self.validate_battery_level(battery_level)
        usage = self._get_or_raise(trip_id).calculate_battery_usage()
        self.complete_trip(trip_id)
        remaining = round(max(0.0, battery_level - usage), 2)
        return {"remaining_battery": remaining, "needs_charging": self.needs_charging(remaining)}
