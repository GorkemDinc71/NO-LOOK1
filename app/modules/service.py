from .base import ChargingSessionBase
from .implementations import (
    FastChargingSession,
    SlowChargingSession,
    SolarChargingSession,
)
from .repository import ChargingSessionRepository
class ChargingSessionService:
    def __init__(self, depo: ChargingSessionRepository):
        if depo is None:
            raise ValueError("Depo nesnesi bos olamaz.")
        self.depo = depo

    def create_session(
        self,
        session_type: str,
        session_id: str,
        vehicle_id: str,
        station_name: str,
        session_date: str,
        start_level: float,
        target_level: float,
        status: str = "planned",
    ) -> ChargingSessionBase:
        if session_type == "slow":
            yeni_oturum = SlowChargingSession(
                session_id=session_id,
                vehicle_id=vehicle_id,
                station_name=station_name,
                session_date=session_date,
                start_level=start_level,
                target_level=target_level,
                status=status,
            )
        elif session_type == "fast":
            yeni_oturum = FastChargingSession(
                session_id=session_id,
                vehicle_id=vehicle_id,
                station_name=station_name,
                session_date=session_date,
                start_level=start_level,
                target_level=target_level,
                status=status,
            )
        elif session_type == "solar":
            yeni_oturum = SolarChargingSession(
                session_id=session_id,
                vehicle_id=vehicle_id,
                station_name=station_name,
                session_date=session_date,
                start_level=start_level,
                target_level=target_level,
                status=status,
            )
        else:
            raise ValueError("Gecersiz oturum tipi: slow, fast veya solar olmali.")

        self.depo.add_session(yeni_oturum)
        return yeni_oturum

    def start_session(self, session_id: str) -> bool:
        oturum = self.depo.get_by_id(session_id)
        if oturum is None:
            return False
        if oturum.status != "planned":
            raise ValueError("Sadece planned durumundaki oturum baslatilabilir.")
        oturum.update_status("charging")
        return True

    def complete_session(self, session_id: str) -> bool:
        oturum = self.depo.get_by_id(session_id)
        if oturum is None:
            return False
        if oturum.status != "charging":
            raise ValueError("Sadece charging durumundaki oturum tamamlanabilir.")
        oturum.update_status("completed")
        return True

    def cancel_session(self, session_id: str) -> bool:
        oturum = self.depo.get_by_id(session_id)
        if oturum is None:
            return False
        if oturum.status == "completed":
            raise ValueError("Tamamlanmis oturum iptal edilemez.")
        oturum.update_status("cancelled")
        return True

    def calculate_session_report(self, session_id: str, battery_capacity_kwh: float):
        oturum = self.depo.get_by_id(session_id)
        if oturum is None:
            return None
        sure = oturum.calculate_duration(battery_capacity_kwh)
        ucret = oturum.calculate_cost(battery_capacity_kwh)
        fark = oturum.calculate_charge_difference()
        rapor = {
            "session_id": oturum.session_id,
            "vehicle_id": oturum.vehicle_id,
            "station_name": oturum.station_name,
            "status": oturum.status,
            "charge_difference": fark,
            "duration_hours": sure,
            "cost": ucret,
        }
        return rapor

    def get_vehicle_summary(self, vehicle_id: str, battery_capacity_kwh: float) -> dict:
        arac_oturumlari = self.depo.get_by_vehicle(vehicle_id)
        toplam_sure = 0.0
        toplam_maliyet = 0.0
        toplam_fark = 0.0

        for oturum in arac_oturumlari:
            toplam_sure = toplam_sure + oturum.calculate_duration(battery_capacity_kwh)
            toplam_maliyet = toplam_maliyet + oturum.calculate_cost(battery_capacity_kwh)
            toplam_fark = toplam_fark + oturum.calculate_charge_difference()

        ozet = {
            "vehicle_id": vehicle_id,
            "session_count": len(arac_oturumlari),
            "total_charge_difference": round(toplam_fark, 2),
            "total_duration_hours": round(toplam_sure, 2),
            "total_cost": round(toplam_maliyet, 2),
        }
        return ozet

    def get_station_summary(self, station_name: str, battery_capacity_kwh: float) -> dict:
        istasyon_oturumlari = self.depo.get_by_station(station_name)
        toplam_sure = 0.0
        toplam_maliyet = 0.0
        toplam_fark = 0.0

        for oturum in istasyon_oturumlari:
            toplam_sure = toplam_sure + oturum.calculate_duration(battery_capacity_kwh)
            toplam_maliyet = toplam_maliyet + oturum.calculate_cost(battery_capacity_kwh)
            toplam_fark = toplam_fark + oturum.calculate_charge_difference()

        ozet = {
            "station_name": station_name,
            "session_count": len(istasyon_oturumlari),
            "total_charge_difference": round(toplam_fark, 2),
            "total_duration_hours": round(toplam_sure, 2),
            "total_cost": round(toplam_maliyet, 2),
        }
        return ozet

    def count_by_status(self, status: str) -> int:
        kayitlar = self.depo.get_by_status(status)
        return len(kayitlar)

    def find_highest_cost_session(self, battery_capacity_kwh: float):
        tum_oturumlar = self.depo.get_all()
        if len(tum_oturumlar) == 0:
            return None

        en_pahali_oturum = tum_oturumlar[0]
        en_yuksek_ucret = en_pahali_oturum.calculate_cost(battery_capacity_kwh)

        for oturum in tum_oturumlar:
            ucret = oturum.calculate_cost(battery_capacity_kwh)
            if ucret > en_yuksek_ucret:
                en_yuksek_ucret = ucret
                en_pahali_oturum = oturum

        return en_pahali_oturum

    def find_longest_session(self, battery_capacity_kwh: float):
        tum_oturumlar = self.depo.get_all()
        if len(tum_oturumlar) == 0:
            return None

        en_uzun_oturum = tum_oturumlar[0]
        en_uzun_sure = en_uzun_oturum.calculate_duration(battery_capacity_kwh)

        for oturum in tum_oturumlar:
            sure = oturum.calculate_duration(battery_capacity_kwh)
            if sure > en_uzun_sure:
                en_uzun_sure = sure
                en_uzun_oturum = oturum

        return en_uzun_oturum
