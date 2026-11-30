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
