from .base import ChargingSessionBase

class ChargingSessionFilter:
    def _init_(self, oturumlar: list):
        if oturumlar is None:
            self.oturumlar = []
        else:
            self.oturumlar = oturumlar

    def filter_by_min_charge_diff(self, min_fark: float) -> list:
        sonuc = []
        for oturum in self.oturumlar:
            if oturum.calculate_charge_difference() >= min_fark:
                sonuc.append(oturum)
        return sonuc

    def filter_by_max_cost(self, battery_capacity_kwh: float, max_ucret: float) -> list:
        sonuc = []
        for oturum in self.oturumlar:
            if oturum.calculate_cost(battery_capacity_kwh) <= max_ucret:
                sonuc.append(oturum)
        return sonuc

    def filter_by_min_duration(self, battery_capacity_kwh: float, min_sure: float) -> list:
        sonuc = []
        for oturum in self.oturumlar:
            if oturum.calculate_duration(battery_capacity_kwh) >= min_sure:
                sonuc.append(oturum)
        return sonuc

    def filter_by_vehicle_and_status(self, vehicle_id: str, status: str) -> list:
        sonuc = []
        for oturum in self.oturumlar:
            if oturum.vehicle_id == vehicle_id and oturum.status == status:
                sonuc.append(oturum)
        return sonuc

    def filter_by_station_and_date(self, station_name: str, session_date: str) -> list:
        sonuc = []
        for oturum in self.oturumlar:
            if oturum.station_name == station_name and oturum.session_date == session_date:
                sonuc.append(oturum)
        return sonuc

    def filter_active_sessions(self) -> list:
        sonuc = []
        for oturum in self.oturumlar:
            if oturum.status == "planned" or oturum.status == "charging":
                sonuc.append(oturum)
        return sonuc

    def filter_finished_sessions(self) -> list:
        sonuc = []
        for oturum in self.oturumlar:
            if oturum.status == "completed" or oturum.status == "cancelled":
                sonuc.append(oturum)
        return sonuc

    def count_filtered(self, liste: list) -> int:
        if liste is None:
            return 0
        return len(liste)

    def build_filtered_summary(self, oturum_listesi: list, battery_capacity_kwh: float) -> dict:
        toplam_fark = 0.0
        toplam_sure = 0.0
        toplam_maliyet = 0.0

        for oturum in oturum_listesi:
            toplam_fark = toplam_fark + oturum.calculate_charge_difference()
            toplam_sure = toplam_sure + oturum.calculate_duration(battery_capacity_kwh)
            toplam_maliyet = toplam_maliyet + oturum.calculate_cost(battery_capacity_kwh)

        ozet = {
            "adet": len(oturum_listesi),
            "toplam_sarj_farki": round(toplam_fark, 2),
            "toplam_sure_saat": round(toplam_sure, 2),
            "toplam_maliyet": round(toplam_maliyet, 2),
        }
        return ozet
