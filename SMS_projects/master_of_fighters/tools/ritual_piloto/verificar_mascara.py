"""Conferir os eventos no banco PSG da candidata e as marcas de exposição."""
from hashlib import sha256
from pathlib import Path
import json
import sys

from audit_psg_quality import decode
from tempo import MASK, IMPACT, CLEAR, TOTAL, VOICES, LENGTH, speaking


def verify(rom, pack, session):
    raw = rom.read_bytes()
    meta = json.loads((session/'sessao.json').read_text())
    assert sha256(raw).hexdigest() == meta['rom_sha256']
    for bank, asset in [(2, 'ritual_audio.bin'), (5, 'ritual_visual.bin')]:
        data = (pack/asset).read_bytes()
        assert data == raw[bank*16384:bank*16384+len(data)]
    first = (pack/'sol.psg').read_bytes()
    assert raw[32768:32768+len(first)] == first
    events, ticks = decode(first)
    # Durante a locução o Z80 deixa de chamar PSGFrame por 51 campos.
    fields = [f for f in range(TOTAL) if not speaking(f) or f in VOICES]
    assert len(fields) == ticks
    levels = [15]*TOTAL
    for tick,kind,ch,value in events:
        if kind == 'v' and ch == 3:
            pos = fields[tick]
            levels[pos:] = [value]*(TOTAL-pos)
    assert levels[IMPACT-1] == 15 and levels[IMPACT] == 0
    assert max(levels[IMPACT:CLEAR]) <= 14 and levels[CLEAR-1] == 14
    assert min(levels[CLEAR:]) == 15
    assert any(ch < 3 and kind == 'v' and value < 15 and fields[tick] > CLEAR
               for tick,kind,ch,value in events)
    marks = json.loads((pack/'marcas.json').read_text())
    cuts = {v['id']:v['frame'] for v in marks['events']}
    assert (cuts['mascara'],cuts['grito'],cuts['onda']) == (MASK,IMPACT,CLEAR)
    hz = json.loads((session/'video.json').read_text())['playback_hz']
    report = dict(rom_sha256=meta['rom_sha256'], session=meta['session'],
                  scope='decoded_psg_in_rom_and_planned_cuts', ticks=ticks,
                  mask_seconds=(CLEAR-MASK)/hz, noise_seconds=(CLEAR-IMPACT)/hz,
                  music_only_seconds=(TOTAL-CLEAR)/hz,
                  noise_attenuation={str(f):levels[f] for f in range(IMPACT-1,TOTAL)
                                     if f in [IMPACT-1,CLEAR] or levels[f]!=levels[f-1]})
    (session/'mascara.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__ == '__main__':
    verify(*map(Path,sys.argv[1:]))
