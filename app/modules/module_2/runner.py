from app.modules.module_2.reports import ChargingSessionReport
from app.modules.module_2.validators import SessionValidator

class ModuleTwoRunner:
    def _init_(self, battery_capacity_kwh: float = 60.0):
        self.batarya_kapasitesi = battery_capacity_kwh
        self.dogrulayici = SessionValidator()
        self.gecerli_kayitlar = []
        self.hatali_kayitlar = []

    def check_session_record(self, kayit: dict) -> bool:
        oturum_tipi = kayit.get("session_type", "")
        oturum_id = kayit.get("session_id", "")
        arac_id = kayit.get("vehicle_id", "")
        istasyon_adi = kayit.get("station_name", "")
        oturum_tarihi = kayit.get("session_date", "")
        baslangic_seviye = kayit.get("start_level", 0.0)
        hedef_seviye = kayit.get("target_level", 0.0)
        durum = kayit.get("status", "")

        hatalar = self.dogrulayici.validate_full_session_record(
            oturum_tipi,
            oturum_id,
            arac_id,
            istasyon_adi,
            oturum_tarihi,
            baslangic_seviye,
            hedef_seviye,
            durum,
            self.batarya_kapasitesi,
        )

        if len(hatalar) == 0:
            self.gecerli_kayitlar.append(kayit)
            return True
        else:
            kayit_ozeti = {
                "session_id": oturum_id,
                "hatalar": hatalar,
            }
            self.hatali_kayitlar.append(kayit_ozeti)
            return False

    def process_records(self, kayit_listesi: list) -> dict:
        islenen_sayisi = 0
        gecerli_sayisi = 0
        hatali_sayisi = 0

        for kayit in kayit_listesi:
            islenen_sayisi = islenen_sayisi + 1
            gecerli_mi = self.check_session_record(kayit)
            if gecerli_mi:
                gecerli_sayisi = gecerli_sayisi + 1
            else:
                hatali_sayisi = hatali_sayisi + 1

        sonuc = {
            "toplam_islenen": islenen_sayisi,
            "gecerli_sayisi": gecerli_sayisi,
            "hatali_sayisi": hatali_sayisi,
        }
        return sonuc

    def filter_valid_by_status(self, aranan_durum: str) -> list:
        eslesen_kayitlar = []
        for kayit in self.gecerli_kayitlar:
            kayit_durumu = kayit.get("status", "")
            if kayit_durumu == aranan_durum:
                eslesen_kayitlar.append(kayit)
        return eslesen_kayitlar

    def filter_valid_by_type(self, aranan_tip: str) -> list:
        eslesen_kayitlar = []
        for kayit in self.gecerli_kayitlar:
            kayit_tipi = kayit.get("session_type", "")
            if kayit_tipi == aranan_tip:
                eslesen_kayitlar.append(kayit)
        return eslesen_kayitlar

    def build_valid_sessions_summary(self) -> str:
        if len(self.gecerli_kayitlar) == 0:
            return "Gecerli kayit bulunmadi."

        satirlar = ["GECERLI KAYIT OZETI"]
        for kayit in self.gecerli_kayitlar:
            kimlik = str(kayit.get("session_id", ""))
            tip = str(kayit.get("session_type", ""))
            istasyon = str(kayit.get("station_name", ""))
            baslangic = str(kayit.get("start_level", 0))
            hedef = str(kayit.get("target_level", 0))
            durum = str(kayit.get("status", ""))

            satir = kimlik + " | " + tip
            satir = satir + " | " + istasyon
            satir = satir + " | %" + baslangic
            satir = satir + " -> %" + hedef
            satir = satir + " | " + durum
            satirlar.append(satir)

        return "\n".join(satirlar)

    def build_error_report(self) -> str:
        if len(self.hatali_kayitlar) == 0:
            return "Hatali kayit bulunmadi."

        satirlar = ["HATALI KAYIT RAPORU"]
        for hatali in self.hatali_kayitlar:
            kimlik = str(hatali.get("session_id", "Bilinmeyen"))
            hata_listesi = hatali.get("hatalar", [])
            satirlar.append("Oturum ID: " + kimlik)
            for hata in hata_listesi:
                satir = "  - " + str(hata)
                satirlar.append(satir)

        return "\n".join(satirlar)

    def build_report_from_sessions(self, oturum_nesneleri: list) -> str:
        raporlayici = ChargingSessionReport(oturum_nesneleri)
        ozet_metin = raporlayici.build_general_summary_text(self.batarya_kapasitesi)
        gecerli_metin = self.build_valid_sessions_summary()
        hata_metni = self.build_error_report()

        birlesik_metin = ozet_metin
        birlesik_metin = birlesik_metin + "\n\n" + gecerli_metin
        birlesik_metin = birlesik_metin + "\n\n" + hata_metni
        return birlesik_metin


def build_sample_records() -> list:
    ornek_kayitlar = [
        {
            "session_type": "fast",
            "session_id": "SES-101",
            "vehicle_id": "VEH-201",
            "station_name": "Merkez Istasyon",
            "session_date": "2026-12-07",
            "start_level": 20.0,
            "target_level": 80.0,
            "status": "completed",
        },
        {
            "session_type": "solar",
            "session_id": "SES-102",
            "vehicle_id": "VEH-202",
            "station_name": "Kampus Istasyonu",
            "session_date": "2026-12-07",
            "start_level": 35.0,
            "target_level": 90.0,
            "status": "charging",
        },
        {
            "session_type": "slow",
            "session_id": "SES-103",
            "vehicle_id": "VEH-203",
            "station_name": "Sahil Istasyonu",
            "session_date": "2026-12-07",
            "start_level": 15.0,
            "target_level": 70.0,
            "status": "planned",
        },
        {
            "session_type": "invalid",
            "session_id": "S1",
            "vehicle_id": "",
            "station_name": "A",
            "session_date": "2026",
            "start_level": 85.0,
            "target_level": 40.0,
            "status": "unknown",
        },
    ]
    return ornek_kayitlar


def run_module_two_demo() -> str:
    calistirici = ModuleTwoRunner(battery_capacity_kwh=60.0)
    ornekler = build_sample_records()
    ozet_sayilar = calistirici.process_records(ornekler)
    gecerli_rapor = calistirici.build_valid_sessions_summary()
    hata_raporu = calistirici.build_error_report()

    islenen_satir = "Islenen kayit: " + str(ozet_sayilar["toplam_islenen"])
    gecerli_satir = "Gecerli kayit: " + str(ozet_sayilar["gecerli_sayisi"])
    hatali_satir = "Hatali kayit: " + str(ozet_sayilar["hatali_sayisi"])

    cikti_satirlari = [
        "MODUL 2 CALISTIRMA OZETI",
        islenen_satir,
        gecerli_satir,
        hatali_satir,
        "",
        gecerli_rapor,
        "",
        hata_raporu,
    ]
    return "\n".join(cikti_satirlari)
