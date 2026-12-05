from .base import ChargingSessionBase

class ChargingSessionReport:
    def _init_(self, oturumlar: list):
        if oturumlar is None:
            self.oturumlar = []
        else:
            self.oturumlar = oturumlar

    def build_session_line(self, oturum: ChargingSessionBase, battery_capacity_kwh: float) -> str:
        fark = oturum.calculate_charge_difference()
        sure = oturum.calculate_duration(battery_capacity_kwh)
        ucret = oturum.calculate_cost(battery_capacity_kwh)
        satir = (
            f"ID={oturum.session_id} | "
            f"Arac={oturum.vehicle_id} | "
            f"Istasyon={oturum.station_name} | "
            f"Tarih={oturum.session_date} | "
            f"Durum={oturum.status} | "
            f"Fark={fark} | "
            f"Sure={sure}s | "
            f"Ucret={ucret}"
        )
        return satir

    def build_all_lines(self, battery_capacity_kwh: float) -> list:
        satirlar = []
        for oturum in self.oturumlar:
            satir = self.build_session_line(oturum, battery_capacity_kwh)
            satirlar.append(satir)
        return satirlar

    def build_lines_by_status(self, status: str, battery_capacity_kwh: float) -> list:
        satirlar = []
        for oturum in self.oturumlar:
            if oturum.status == status:
                satir = self.build_session_line(oturum, battery_capacity_kwh)
                satirlar.append(satir)
        return satirlar

    def build_lines_by_type(self, session_type_name: str, battery_capacity_kwh: float) -> list:
        satirlar = []
        for oturum in self.oturumlar:
            if type(oturum)._name_ == session_type_name:
                satir = self.build_session_line(oturum, battery_capacity_kwh)
                satirlar.append(satir)
        return satirlar

    def build_text_report(self, baslik: str, battery_capacity_kwh: float) -> str:
        satirlar = []
        satirlar.append(baslik)
        satirlar.append("Toplam kayit: " + str(len(self.oturumlar)))

        for oturum in self.oturumlar:
            detay = self.build_session_line(oturum, battery_capacity_kwh)
            satirlar.append("- " + detay)

        metin = "\n".join(satirlar)
        return metin

    def group_count_by_status(self) -> dict:
        sayim = {}
        for oturum in self.oturumlar:
            durum = oturum.status
            if durum in sayim:
                sayim[durum] = sayim[durum] + 1
            else:
                sayim[durum] = 1
        return sayim

    def group_cost_by_vehicle(self, battery_capacity_kwh: float) -> dict:
        maliyetler = {}
        for oturum in self.oturumlar:
            arac = oturum.vehicle_id
            ucret = oturum.calculate_cost(battery_capacity_kwh)
            if arac in maliyetler:
                maliyetler[arac] = round(maliyetler[arac] + ucret, 2)
            else:
                maliyetler[arac] = round(ucret, 2)
        return maliyetler

    def group_duration_by_station(self, battery_capacity_kwh: float) -> dict:
        sureler = {}
        for oturum in self.oturumlar:
            istasyon = oturum.station_name
            sure = oturum.calculate_duration(battery_capacity_kwh)
            if istasyon in sureler:
                sureler[istasyon] = round(sureler[istasyon] + sure, 2)
            else:
                sureler[istasyon] = round(sure, 2)
        return sureler

    def group_charge_diff_by_vehicle(self) -> dict:
        farklar = {}
        for oturum in self.oturumlar:
            arac = oturum.vehicle_id
            fark = oturum.calculate_charge_difference()
            if arac in farklar:
                farklar[arac] = round(farklar[arac] + fark, 2)
            else:
                farklar[arac] = round(fark, 2)
        return farklar

    def build_comparison_table(self, battery_capacity_kwh: float) -> list:
        tablo = []
        for oturum in self.oturumlar:
            kayit = {
                "session_id": oturum.session_id,
                "tur": type(oturum)._name_,
                "fark": oturum.calculate_charge_difference(),
                "sure": oturum.calculate_duration(battery_capacity_kwh),
                "ucret": oturum.calculate_cost(battery_capacity_kwh),
            }
            tablo.append(kayit)
        return tablo

    def build_general_summary_text(self, battery_capacity_kwh: float) -> str:
        toplam_kayit = len(self.oturumlar)
        toplam_sure = 0.0
        toplam_ucret = 0.0

        for oturum in self.oturumlar:
            toplam_sure = toplam_sure + oturum.calculate_duration(battery_capacity_kwh)
            toplam_ucret = toplam_ucret + oturum.calculate_cost(battery_capacity_kwh)

        durum_dagilimi = self.group_count_by_status()
        satirlar = [
            "GENEL OZET",
            "Kayit sayisi: " + str(toplam_kayit),
            "Toplam sure (saat): " + str(round(toplam_sure, 2)),
            "Toplam ucret: " + str(round(toplam_ucret, 2)),
            "Durum dagilimi: " + str(durum_dagilimi),
        ]
        return "\n".join(satirlar)
