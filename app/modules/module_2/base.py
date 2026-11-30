from abc import ABC, abstractmethod
from datetime import datetime

class ChargingSessionBase(ABC):
    VALID_STATUSES = ("planned", "charging", "completed", "cancelled")

    def _init_(
        self,
        session_id: str,
        vehicle_id: str,
        station_name: str,
        session_date: str,
        start_level: float,
        target_level: float,
        status: str = "planned",
    ):
        self.session_id = session_id
        self.vehicle_id = vehicle_id
        self.station_name = station_name
        self.session_date = session_date
        self.start_level = start_level
        self.target_level = target_level
        self.status = status

    @property
    def session_id(self) -> str:
        return self._session_id

    @session_id.setter
    def session_id(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Oturum ID boş bırakılamaz.")
        self._session_id = value.strip()

    @property
    def vehicle_id(self) -> str:
        return self._vehicle_id

    @vehicle_id.setter
    def vehicle_id(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Araç ID boş bırakılamaz.")
        self._vehicle_id = value.strip()

    @property
    def station_name(self) -> str:
        return self._station_name

    @station_name.setter
    def station_name(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("İstasyon adı boş bırakılamaz.")
        self._station_name = value.strip()

    @property
    def session_date(self) -> str:
        return self._session_date

    @session_date.setter
    def session_date(self, value: str) -> None:
        clean_date = value.strip()
        if not self.is_valid_date(clean_date):
            raise ValueError("Tarih formatı YYYY-AA-GG şeklinde olmalıdır.")
        self._session_date = clean_date

    @property
    def start_level(self) -> float:
        return self._start_level

    @start_level.setter
    def start_level(self, value: float) -> None:
        if not (0 <= value <= 100):
            raise ValueError("Başlangıç batarya seviyesi 0 ile 100 arasında olmalıdır.")
        self._start_level = float(value)

    @property
    def target_level(self) -> float:
        return self._target_level

    @target_level.setter
    def target_level(self, value: float) -> None:
        if not (0 <= value <= 100):
            raise ValueError("Hedef batarya seviyesi 0 ile 100 arasında olmalıdır.")
        if hasattr(self, "_start_level") and value <= self._start_level:
            raise ValueError("Hedef seviye başlangıç seviyesinden büyük olmalıdır.")
        self._target_level = float(value)

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        if value not in self.VALID_STATUSES:
            raise ValueError(f"Geçersiz oturum durumu: {value}")
        self._status = value

    def calculate_charge_difference(self) -> float:
        return self._target_level - self._start_level

    def update_status(self, new_status: str) -> None:
        self.status = new_status

    @staticmethod
    def is_valid_date(date_text: str) -> bool:
        try:
            datetime.strptime(date_text, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    @classmethod
    def get_valid_statuses(cls) -> tuple:
        return cls.VALID_STATUSES

    @abstractmethod
    def calculate_duration(self, battery_capacity_kwh: float) -> float:
        pass

    @abstractmethod
    def calculate_cost(self, battery_capacity_kwh: float) -> float:
        pass

    def _str_(self) -> str:
        return (
            f"[{self.session_id}] Araç: {self.vehicle_id} | "
            f"İstasyon: {self.station_name} | "
            f"%{self.start_level:.0f} -> %{self.target_level:.0f} | "
            f"Durum: {self.status}"
        )
