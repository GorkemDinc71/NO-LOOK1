from datetime import timedelta

from app.modules.module_3.base import InvalidTripError
from app.modules.module_3.repository import TripRepository


# Sefer planlama, çakışma ve toplu iptal işlerini yöneten servis
class TripScheduler:
    # Planlama yapılacak sefer deposunu alır
    def __init__(self, repository):
        self._repo = repository

    # Sefer listesinden yeni bir depo kurup planlayıcı üretir
    @classmethod
    def from_trips(cls, trips):
        repository = TripRepository()
        for trip in trips:
            repository.add(trip)
        return cls(repository)

    # Seferin iptal edilebilir durumda olup olmadığını söyler
    @staticmethod
    def is_cancellable(trip):
        return trip.status in ("planned", "active")

    # Id ile sefer getirir, yoksa hata verir
    def _get_or_raise(self, trip_id):
        trip = self._repo.get_by_id(trip_id)
        if trip is None:
            raise InvalidTripError(f"Sefer bulunamadı: {trip_id}")
        return trip

    # Planlı seferin tarihini değiştirir
    def reschedule(self, trip_id, new_date):
        trip = self._get_or_raise(trip_id)
        if trip.status != "planned":
            raise InvalidTripError("Sadece planlı seferin tarihi değiştirilebilir.")
        if self.has_conflict(trip.driver_name, new_date, ignore_trip_id=trip_id):
            raise InvalidTripError("Sürücünün bu tarihte başka seferi var.")
        trip.trip_date = new_date
        return trip

    # Sürücünün verilen tarihteki geçerli seferlerini bulur
    def find_conflicts(self, driver_name, trip_date, ignore_trip_id=None):
        return [
            t for t in self._repo.get_all()
            if t.driver_name == driver_name and t.trip_date == trip_date
            and t.trip_id != ignore_trip_id and self.is_cancellable(t)
        ]

    # Sürücünün o tarihte çakışan seferi var mı kontrol eder
    def has_conflict(self, driver_name, trip_date, ignore_trip_id=None):
        return bool(self.find_conflicts(driver_name, trip_date, ignore_trip_id))

    # Verilen seferlerden iptal edilebilenleri iptal eder
    def _cancel_many(self, trips):
        cancelled = [t for t in trips if self.is_cancellable(t)]
        for trip in cancelled:
            trip.cancel()
        return len(cancelled)

    # Araca ait tüm geçerli seferleri iptal eder
    def cancel_all_by_vehicle(self, vehicle_id):
        return self._cancel_many(self._repo.filter_by_vehicle(vehicle_id))

    # Sürücüye ait tüm geçerli seferleri iptal eder
    def cancel_all_by_driver(self, driver_name):
        return self._cancel_many([t for t in self._repo.get_all() if t.driver_name == driver_name])

    # Verilen tarihten itibaren belirli gün içindeki planlı seferleri sıralar
    def upcoming(self, from_date, days):
        end_date = from_date + timedelta(days=days)
        planned = [t for t in self._repo.filter_by_date_range(from_date, end_date) if t.status == "planned"]
        return sorted(planned, key=lambda t: t.trip_date)
