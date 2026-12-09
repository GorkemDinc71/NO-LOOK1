from app.modules.module_3.base import InvalidTripError
from app.modules.module_3.implementations import DeliveryTrip, PassengerTrip


# Soğuk zincir teslimatı: hedef sıcaklığa göre soğutma tüketimi eklenir
class RefrigeratedTrip(DeliveryTrip):
    COOLING_PERCENT_PER_DEGREE = 0.05
    MAX_TEMP = 10

    # Hedef sıcaklığı ekler
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, delivery_count, target_temp, status="planned"):
        super().__init__(trip_id, vehicle_id, driver_name, distance_km, trip_date, delivery_count, status)
        self._target_temp = self.MAX_TEMP
        self.target_temp = target_temp

    # Soğutma hedef sıcaklığı (derece)
    @property
    def target_temp(self):
        return self._target_temp

    # Sıcaklık -30 ile 10 derece arasında olmalı
    @target_temp.setter
    def target_temp(self, value):
        if not isinstance(value, (int, float)) or not -30 <= value <= self.MAX_TEMP:
            raise InvalidTripError("Hedef sıcaklık -30 ile 10 derece arasında olmalı.")
        self._target_temp = value

    # Teslimat tüketimine soğutma tüketimini ekler
    def calculate_battery_usage(self):
        cooling = (self.MAX_TEMP - self._target_temp) * self.COOLING_PERCENT_PER_DEGREE
        return super().calculate_battery_usage() + cooling

    # Tür adını döndürür
    def get_trip_type(self):
        return "Refrigerated"


# Servis hattı: her ek durak yolcu seferinin tüketimini artırır
class ShuttleTrip(PassengerTrip):
    PERCENT_PER_STOP = 0.2

    # Hat üzerindeki durak sayısını ekler
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, passenger_count, route_stops, status="planned"):
        super().__init__(trip_id, vehicle_id, driver_name, distance_km, trip_date, passenger_count, status)
        self._route_stops = 1
        self.route_stops = route_stops

    # Hattaki durak sayısı
    @property
    def route_stops(self):
        return self._route_stops

    # Durak sayısı en az 1 olmalı
    @route_stops.setter
    def route_stops(self, value):
        if not isinstance(value, int) or value < 1:
            raise InvalidTripError("Durak sayısı en az 1 olmalı.")
        self._route_stops = value

    # Yolcu seferi tüketimine durak tüketimini ekler
    def calculate_battery_usage(self):
        return super().calculate_battery_usage() + self._route_stops * self.PERCENT_PER_STOP

    # Tür adını döndürür
    def get_trip_type(self):
        return "Shuttle"
