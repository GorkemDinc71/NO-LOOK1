from app.modules.module_3.repository import TripRepository


# Sefer verilerinden istatistik ve rapor üreten analiz sınıfı
class TripAnalytics:
    # Analiz yapılacak sefer deposunu alır
    def __init__(self, repository):
        self._repo = repository

    # Sefer listesinden yeni bir depo kurup analiz nesnesi üretir
    @classmethod
    def from_trips(cls, trips):
        repository = TripRepository()
        for trip in trips:
            repository.add(trip)
        return cls(repository)

    # Parçanın bütüne yüzdesini hesaplar
    @staticmethod
    def percent(part, total):
        return round(part / total * 100, 1) if total else 0.0

    # Ortalama değeri hesaplar, liste boşsa sıfır döndürür
    @staticmethod
    def average(values):
        return round(sum(values) / len(values), 2) if values else 0.0

    # Sürücünün sefer istatistiklerini özetler
    def driver_summary(self, driver_name):
        trips = [t for t in self._repo.get_all() if t.driver_name == driver_name]
        completed = [t for t in trips if t.status == "completed"]
        return {
            "trip_count": len(trips),
            "completed": len(completed),
            "completion_rate": self.percent(len(completed), len(trips)),
            "total_km": sum(t.distance_km for t in completed),
            "average_km": self.average([t.distance_km for t in completed]),
        }

    # Belirli ayda tamamlanan seferlerin toplam km değerini verir
    def monthly_km(self, year, month):
        return sum(
            t.distance_km for t in self._repo.get_all()
            if t.status == "completed" and t.trip_date.year == year and t.trip_date.month == month
        )

    # En çok sefer yapan sürücüyü döndürür
    def busiest_driver(self):
        counts = {}
        for trip in self._repo.get_all():
            counts[trip.driver_name] = counts.get(trip.driver_name, 0) + 1
        return max(counts, key=counts.get) if counts else None

    # Sefer türüne göre ortalama mesafeyi hesaplar
    def average_distance_by_type(self):
        grouped = {}
        for trip in self._repo.get_all():
            grouped.setdefault(trip.get_trip_type(), []).append(trip.distance_km)
        return {name: self.average(values) for name, values in grouped.items()}

    # Verilen ölçütlerin hepsine uyan seferleri arar
    def search(self, driver_name=None, vehicle_id=None, status=None, min_km=None):
        results = self._repo.get_all()
        if driver_name is not None:
            results = [t for t in results if t.driver_name == driver_name]
        if vehicle_id is not None:
            results = [t for t in results if t.vehicle_id == vehicle_id]
        if status is not None:
            results = [t for t in results if t.status == status]
        if min_km is not None:
            results = [t for t in results if t.distance_km >= min_km]
        return results
