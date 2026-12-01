from .base import InvalidTripError


# Sefer kayıtlarını bellekte sözlükte tutan depo sınıfı
class TripRepository:
    # Boş bir sefer deposu oluşturur
    def __init__(self):
        self._trips = {}

    # Yeni sefer ekler, aynı id varsa hata verir
    def add(self, trip):
        if trip.trip_id in self._trips:
            raise InvalidTripError(f"Bu sefer zaten kayıtlı: {trip.trip_id}")
        self._trips[trip.trip_id] = trip

    # Seferi id ile siler, yoksa hata verir
    def remove(self, trip_id):
        if trip_id not in self._trips:
            raise InvalidTripError(f"Sefer bulunamadı: {trip_id}")
        del self._trips[trip_id]

    # Seferi id ile bulur, yoksa None döndürür
    def get_by_id(self, trip_id):
        return self._trips.get(trip_id)

    # Tüm seferleri liste olarak verir
    def get_all(self):
        return list(self._trips.values())

    # Araca ait seferleri filtreler
    def filter_by_vehicle(self, vehicle_id):
        return [t for t in self._trips.values() if t.vehicle_id == vehicle_id]

    # Belirli duruma sahip seferleri filtreler
    def filter_by_status(self, status):
        return [t for t in self._trips.values() if t.status == status]

    # Tarih aralığındaki seferleri filtreler
    def filter_by_date_range(self, start_date, end_date):
        if start_date > end_date:
            raise InvalidTripError("Başlangıç tarihi bitişten büyük olamaz.")
        return [t for t in self._trips.values() if start_date <= t.trip_date <= end_date]

    # Kayıtlı sefer sayısını verir
    def count(self):
        return len(self._trips)
