from.base import ChargingSessionBase

class ChargingSessionRepository:
    def _init_(self):
        self.oturumlar = []

    def add_session(self, session: ChargingSessionBase) -> None:
        if session is None:
            raise ValueError("Oturum bos olamaz.")
        for kayitli in self.oturumlar:
            if kayitli.session_id == session.session_id:
                raise ValueError("Bu oturum ID zaten kayitli.")
        self.oturumlar.append(session)

    def has_session(self, session_id: str) -> bool:
        for kayitli in self.oturumlar:
            if kayitli.session_id == session_id:
                return True
        return False

    def get_by_id(self, session_id: str):
        for kayitli in self.oturumlar:
            if kayitli.session_id == session_id:
                return kayitli
        return None

    def get_all(self) -> list:
        liste = []
        for kayitli in self.oturumlar:
            liste.append(kayitli)
        return liste

    def get_by_vehicle(self, vehicle_id: str) -> list:
        sonuc = []
        for kayitli in self.oturumlar:
            if kayitli.vehicle_id == vehicle_id:
                sonuc.append(kayitli)
        return sonuc

    def get_by_station(self, station_name: str) -> list:
        sonuc = []
        for kayitli in self.oturumlar:
            if kayitli.station_name == station_name:
                sonuc.append(kayitli)
        return sonuc

    def get_by_status(self, status: str) -> list:
        sonuc = []
        for kayitli in self.oturumlar:
            if kayitli.status == status:
                sonuc.append(kayitli)
        return sonuc

    def get_by_date(self, session_date: str) -> list:
        sonuc = []
        for kayitli in self.oturumlar:
            if kayitli.session_date == session_date:
                sonuc.append(kayitli)
        return sonuc

    def get_by_type(self, session_type_name: str) -> list:
        sonuc = []
        for kayitli in self.oturumlar:
            if type(kayitli)._name_ == session_type_name:
                sonuc.append(kayitli)
        return sonuc

    def update_session_status(self, session_id: str, new_status: str) -> bool:
        for kayitli in self.oturumlar:
            if kayitli.session_id == session_id:
                kayitli.update_status(new_status)
                return True
        return False

    def total_duration(self, battery_capacity_kwh: float) -> float:
        toplam = 0.0
        for kayitli in self.oturumlar:
            sure = kayitli.calculate_duration(battery_capacity_kwh)
            toplam = toplam + sure
        return round(toplam, 2)

    def total_cost(self, battery_capacity_kwh: float) -> float:
        toplam = 0.0
        for kayitli in self.oturumlar:
            ucret = kayitli.calculate_cost(battery_capacity_kwh)
            toplam = toplam + ucret
        return round(toplam, 2)

    def total_charge_difference(self) -> float:
        toplam_fark = 0.0
        for kayitli in self.oturumlar:
            fark = kayitli.calculate_charge_difference()
            toplam_fark = toplam_fark + fark
        return round(toplam_fark, 2)

    def remove_session(self, session_id: str) -> bool:
        for kayitli in self.oturumlar:
            if kayitli.session_id == session_id:
                self.oturumlar.remove(kayitli)
                return True
        return False

    def remove_by_status(self, status: str) -> int:
        kalanlar = []
        silinen_sayisi = 0
        for kayitli in self.oturumlar:
            if kayitli.status == status:
                silinen_sayisi = silinen_sayisi + 1
            else:
                kalanlar.append(kayitli)
        self.oturumlar = kalanlar
        return silinen_sayisi

    def clear_all(self) -> int:
        adet = len(self.oturumlar)
        self.oturumlar = []
        return adet

    def count(self) -> int:
        return len(self.oturumlar)

    def build_summary(self, battery_capacity_kwh: float) -> dict:
        ozet = {
            "toplam_oturum": self.count(),
            "toplam_sarj_farki": self.total_charge_difference(),
            "toplam_sure_saat": self.total_duration(battery_capacity_kwh),
            "toplam_maliyet": self.total_cost(battery_capacity_kwh),
        }
        return ozet
