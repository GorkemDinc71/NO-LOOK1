# Aynı plakalı ikinci araç eklenmeye çalışıldığında fırlatılır
class DuplicatePlateError(ValueError):
    pass


# Kurala aykırı durum geçişinde fırlatılır
class InvalidStatusTransitionError(ValueError):
    pass


# Batarya istenen mesafe için yetmediğinde fırlatılır
class InsufficientBatteryError(ValueError):
    pass
