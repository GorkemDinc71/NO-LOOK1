from .base import ChargingSessionBase

class SlowChargingSession(ChargingSessionBase):
    def _init_(
        self,
        session_id: str,
        vehicle_id: str,
        station_name: str,
        session_date: str,
        start_level: float,
        target_level: float,
        power_kw: float = 7.4,
        unit_price: float = 6.5,
        status: str = "planned",
    ):
        super()._init_(
            session_id=session_id,
            vehicle_id=vehicle_id,
            station_name=station_name,
            session_date=session_date,
            start_level=start_level,
            target_level=target_level,
            status=status,
        )
        self.power_kw = power_kw
        self.unit_price = unit_price

    def calculate_duration(self, battery_capacity_kwh: float) -> float:
        fark = self.target_level - self.start_level
        if fark < 0:
            fark = 0
        lazim_kwh = (fark / 100) * battery_capacity_kwh
        sure = lazim_kwh / self.power_kw
        return round(sure, 2)

    def calculate_cost(self, battery_capacity_kwh: float) -> float:
        fark = self.target_level - self.start_level
        if fark < 0:
            fark = 0
        lazim_kwh = (fark / 100) * battery_capacity_kwh
        ucret = lazim_kwh * self.unit_price
        return round(ucret, 2)

class FastChargingSession(ChargingSessionBase):
    def _init_(
        self,
        session_id: str,
        vehicle_id: str,
        station_name: str,
        session_date: str,
        start_level: float,
        target_level: float,
        power_kw: float = 60.0,
        unit_price: float = 9.5,
        status: str = "planned",
    ):
        super()._init_(
            session_id=session_id,
            vehicle_id=vehicle_id,
            station_name=station_name,
            session_date=session_date,
            start_level=start_level,
            target_level=target_level,
            status=status,
        )
        self.power_kw = power_kw
        self.unit_price = unit_price

    def calculate_duration(self, battery_capacity_kwh: float) -> float:
        fark = self.target_level - self.start_level
        if fark < 0:
            fark = 0
        lazim_kwh = (fark / 100) * battery_capacity_kwh
        sure = lazim_kwh / self.power_kw
        return round(sure, 2)

    def calculate_cost(self, battery_capacity_kwh: float) -> float:
        fark = self.target_level - self.start_level
        if fark < 0:
            fark = 0
        lazim_kwh = (fark / 100) * battery_capacity_kwh
        ucret = lazim_kwh * self.unit_price
        return round(ucret, 2)

class SolarChargingSession(ChargingSessionBase):
    def _init_(
        self,
        session_id: str,
        vehicle_id: str,
        station_name: str,
        session_date: str,
        start_level: float,
        target_level: float,
        power_kw: float = 11.0,
        unit_price: float = 4.0,
        solar_ratio: float = 0.7,
        status: str = "planned",
    ):
        super()._init_(
            session_id=session_id,
            vehicle_id=vehicle_id,
            station_name=station_name,
            session_date=session_date,
            start_level=start_level,
            target_level=target_level,
            status=status,
        )
        self.power_kw = power_kw
        self.unit_price = unit_price
        self.solar_ratio = solar_ratio

    def calculate_duration(self, battery_capacity_kwh: float) -> float:
        fark = self.target_level - self.start_level
        if fark < 0:
            fark = 0
        lazim_kwh = (fark / 100) * battery_capacity_kwh
        etkili_guc = self.power_kw * self.solar_ratio
        if etkili_guc < 0.1:
            etkili_guc = 0.1
        sure = lazim_kwh / etkili_guc
        return round(sure, 2)

    def calculate_cost(self, battery_capacity_kwh: float) -> float:
        fark = self.target_level - self.start_level
        if fark < 0:
            fark = 0
        lazim_kwh = (fark / 100) * battery_capacity_kwh
        indirim_orani = self.solar_ratio * 0.5
        indirimli_fiyat = self.unit_price * (1 - indirim_orani)
        ucret = lazim_kwh * indirimli_fiyat
        return round(ucret, 2)
