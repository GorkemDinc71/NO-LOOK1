from .base import TripBase, InvalidTripError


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
