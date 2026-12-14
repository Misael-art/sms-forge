"""Marcas NTSC em campos, origem zero, fim exclusivo."""
CUTS = (0, 24, 44, 66, 162, 202, 254, 286, 318, 350)
EYES = (88, 150)
CALL, CRY = 94, 184
LENGTH = 52
TOTAL = 416
VOICES = (CALL, CRY)
BEATS = (24, 44, 66, 88, 162, 236, 254, 286, 318, 350, 382)


def speaking(f):
    return any(start <= f < start + LENGTH for start in VOICES)
