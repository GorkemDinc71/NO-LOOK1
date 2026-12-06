class SessionValidator:
    def _init_(self):
        self.gecerli_tipler = ["slow", "fast", "solar"]
        self.gecerli_durumlar = ["planned", "charging", "completed", "cancelled"]

    def validate_session_type(self, session_type: str) -> bool:
        for tip in self.gecerli_tipler:
            if tip == session_type:
                return True
        return False

    def validate_status(self, status: str) -> bool:
        for durum in self.gecerli_durumlar:
            if durum == status:
                return True
        return False

    def validate_positive_number(self, deger: float) -> bool:
        if deger > 0:
            return True
        else:
            return False

    def validate_battery_capacity(self, battery_capacity_kwh: float) -> bool:
        if self.validate_positive_number(battery_capacity_kwh):
            return True
        else:
            return False

    def validate_charge_level(self, level: float) -> bool:
        if level >= 0 and level <= 100:
            return True
        else:
            return False

    def validate_level_range(self, start_level: float, target_level: float) -> bool:
        if not self.validate_charge_level(start_level):
            return False
        if not self.validate_charge_level(target_level):
            return False
        if target_level >= start_level:
            return True
        else:
            return False

    def validate_charge_step(self, start_level: float, target_level: float) -> bool:
        if not self.validate_level_range(start_level, target_level):
            return False
        fark = target_level - start_level
        if fark >= 0 and fark <= 100:
            return True
        else:
            return False

    def validate_non_empty_text(self, text: str) -> bool:
        if text is None:
            return False
        temiz_metin = text.strip()
        if len(temiz_metin) > 0:
            return True
        else:
            return False

    def validate_session_id(self, session_id: str) -> bool:
        if not self.validate_non_empty_text(session_id):
            return False
        temiz_id = session_id.strip()
        if len(temiz_id) >= 3:
            return True
        else:
            return False

    def validate_vehicle_id(self, vehicle_id: str) -> bool:
        if not self.validate_non_empty_text(vehicle_id):
            return False
        temiz_arac = vehicle_id.strip()
        if len(temiz_arac) >= 3:
            return True
        else:
            return False

    def validate_station_name(self, station_name: str) -> bool:
        if not self.validate_non_empty_text(station_name):
            return False
        temiz_istasyon = station_name.strip()
        if len(temiz_istasyon) >= 2:
            return True
        else:
            return False

    def validate_date_text(self, session_date: str) -> bool:
        if not self.validate_non_empty_text(session_date):
            return False
        temiz_tarih = session_date.strip()
        if len(temiz_tarih) >= 8:
            return True
        else:
            return False

    def validate_new_session_data(
        self,
        session_type: str,
        session_id: str,
        vehicle_id: str,
        station_name: str,
        session_date: str,
        start_level: float,
        target_level: float,
        status: str,
    ) -> list:
        hatalar = []

        if not self.validate_session_type(session_type):
            hatalar.append("Gecersiz oturum tipi.")

        if not self.validate_session_id(session_id):
            hatalar.append("Oturum ID gecersiz veya cok kisa.")

        if not self.validate_vehicle_id(vehicle_id):
            hatalar.append("Arac ID gecersiz veya cok kisa.")

        if not self.validate_station_name(station_name):
            hatalar.append("Istasyon adi gecersiz veya cok kisa.")

        if not self.validate_date_text(session_date):
            hatalar.append("Oturum tarihi gecersiz.")

        if not self.validate_charge_step(start_level, target_level):
            hatalar.append("Baslangic ve hedef sarj seviyeleri gecersiz.")

        if not self.validate_status(status):
            hatalar.append("Gecersiz oturum durumu.")

        return hatalar

    def validate_update_data(self, yeni_durum: str, yeni_hedef: float, mevcut_baslangic: float) -> list:
        hatalar = []

        if not self.validate_status(yeni_durum):
            hatalar.append("Guncelleme icin durum gecersiz.")

        if not self.validate_charge_step(mevcut_baslangic, yeni_hedef):
            hatalar.append("Guncelleme icin hedef seviye gecersiz.")

        return hatalar

    def validate_full_session_record(
        self,
        session_type: str,
        session_id: str,
        vehicle_id: str,
        station_name: str,
        session_date: str,
        start_level: float,
        target_level: float,
        status: str,
        battery_capacity_kwh: float,
    ) -> list:
        hatalar = self.validate_new_session_data(
            session_type,
            session_id,
            vehicle_id,
            station_name,
            session_date,
            start_level,
            target_level,
            status,
        )

        if not self.validate_battery_capacity(battery_capacity_kwh):
            hatalar.append("Batarya kapasitesi pozitif olmalidir.")

        return hatalar
