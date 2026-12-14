"""Marcas NTSC em campos, origem zero, fim exclusivo."""
EYES = (88, 150)
CALL, CRY = 94, 184
LENGTH = 52
VOICES = (CALL, CRY)

# Abrir a mandíbula no ataque. O ruído termina ao publicar a onda inteira.
MASK, IMPACT, RISE, CLEAR = 254, 302, 374, 446
TOTAL = CLEAR+98
COALS = (326, 334, 342, 350, 358, 366)
FRONT = tuple(range(RISE, CLEAR, 8))
CUTS = (0, 24, 44, 66, 162, 202, MASK, IMPACT, IMPACT+6, IMPACT+12,
        *COALS, *FRONT, CLEAR, CLEAR+32)
BEATS = (24, 44, 66, 88, 162, 236, MASK, IMPACT, CLEAR, CLEAR+32, CLEAR+64)


def speaking(f):
    return any(start <= f < start + LENGTH for start in VOICES)
