"""Empacota pranchas autorais em cels e páginas para o piloto A Boca do Sol."""
import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

# Uma única tabela física para a cena. As chaves RGB da fonte distinguem
# cinza de sombra, contorno, sombra do tecido, pele e reflexo da cerâmica.
INK = (0x00, 0x15, 0x2A, 0x3F, 0x3F, 0x01, 0x02, 0x03, 0x07,
       0x06, 0x1B, 0x1B, 0x2F, 0x0B, 0x0F, 0x3F)
SWATCHES = (
    (0, "04040b"), (0, "1b0b07"), (1, "494855"), (1, "666373"),
    (2, "a5a5b2"), (3, "d1d0dc"), (4, "f3f4f8"),
    (5, "380609"), (6, "8d0e1c"), (7, "cf0f18"), (8, "ff8306"),
    (9, "9a4417"), (10, "dd763a"), (11, "ffa870"), (11, "c3ae83"),
    (12, "f6ecd5"), (13, "ffc54a"), (14, "fffb50"), (15, "ffffff")
)
VOICE = 124
NAMES = ('abrir', 'juntar', 'selar', 'trancar', 'erguer', 'romper',
         'mascara', 'grito', 'onda', 'brasa')
PNT = (0x3800, 0x3000)


def rgb_palette(palette):
    return bytes(((ink >> shift) & 3) * 85 for ink in palette for shift in (0, 2, 4))


def indexed(source, size):
    """Tradução por chaves de tinta, sem dithering nem reamostragem de índices."""
    key = Image.new('P', (1, 1))
    key.putpalette(b''.join(bytes.fromhex(s) for _, s in SWATCHES))
    reduced = source.resize(size, Image.Resampling.NEAREST)
    mapped = reduced.quantize(palette=key, dither=Image.Dither.NONE)
    result = mapped.point([i for i, _ in SWATCHES] + [0] * (256-len(SWATCHES)))
    result.putpalette(rgb_palette(INK) + bytes(720))
    return result


def cel():
    page = Image.new('P', (256, 192))
    page.putpalette(rgb_palette(INK) + bytes(720))
    return page


def compose(a, b):
    if a.size != (1254, 1254) or b.size != (1254, 1254):
        raise ValueError('Confira a prancha e os recortes de autoria')
    body = indexed(a, (176, 176))
    pix = np.array(body)
    brow = pix[27:48, 56:120]
    brow[np.isin(brow, [8, 13, 14])] = 14
    pix[pix == 15] = 4
    pix[pix == 12] = 3
    pix[pix == 7] = 6
    pix[pix == 8] = 11
    body.frombytes(pix.tobytes())
    page = cel()
    page.paste(body, (40, 16))
    page.paste(ImageOps.mirror(body.crop((0, 0, 88, 176))), (128, 16))
    edge = indexed(b.crop((113, 627, 541, 1254)), (8, 64))
    edge = edge.point([0 if not k else 7 if k <= 7 else 8 if k <= 11 else 12
                       if k < 15 else 15 for k in range(256)])
    for x0, fx in ((32, edge), (216, ImageOps.mirror(edge))):
        page.paste(fx, (x0, 128), fx.point([0] + [255]*255, mode='L'))
    pages = [page]
    for x in (0, 627):
        mask = indexed(b.crop((x, 0, x + 627, 627)), (192, 192))
        page = cel()
        page.paste(mask, (32, 0))
        page.paste(ImageOps.mirror(mask.crop((0, 0, 96, 192))), (128, 0))
        pages.append(page)
    for x in (0, 627):
        fire = indexed(b.crop((x, 627, x + 627, 1254)), (64, 192))
        page = cel()
        page.paste(fire)
        page.paste(fire, (128, 0))
        page.paste(ImageOps.mirror(fire), (64, 0))
        page.paste(ImageOps.mirror(fire), (192, 0))
        if x:
            page.paste(pages[3].crop((0, 0, 64, 192)), (0, 0))
            page.paste(pages[3].crop((64, 0, 128, 192)), (192, 0))
        pages.append(page)
    return pages


def patterns(page):
    """Deduplicação sem perda. Reconstrução do cel pelo VDP usa só H e V."""
    alias = {}
    cells = []
    for y in range(0, 192, 8):
        for x in range(0, 256, 8):
            t = page.crop((x, y, x+8, y+8))
            raw = t.tobytes()
            if raw not in alias:
                flipped = ImageOps.flip(t)
                for flags, variant in ((0, t), (0x200, ImageOps.mirror(t)),
                                       (0x400, flipped), (0x600, ImageOps.mirror(flipped))):
                    alias.setdefault(variant.tobytes(), (raw, flags))
            cells.append(alias[raw])
    return cells


def encode(tile):
    pixels = np.frombuffer(tile, np.uint8).reshape(8, 1, 8)
    planes = ((pixels >> np.arange(4)[None, :, None]) & 1)
    return np.packbits(planes, axis=2).tobytes()


def layout(cells, old, first):
    """Os padrões da página ativa ficam protegidos até a próxima publicação."""
    current = dict.fromkeys(t for t, _ in cells)
    used = set(old.values())
    free = []
    for k in range(first, 384):
        if k not in used:
            if not free or free[-1][-1] != k - 1:
                free.append([])
            free[-1].append(k)
    spare = sum(sorted(free, key=len, reverse=True), [])
    missing = [t for t in current if t not in old]
    if len(missing) > len(spare):
        raise ValueError(f'Precisamos de {len(missing)} padrões, disponíveis {len(spare)}')
    active = {t: old[t] for t in current if t in old}
    active.update(zip(missing, spare))
    runs = []
    for t in missing:
        dst = active[t] * 32
        if not runs or runs[-1][0] + len(runs[-1][1]) != dst:
            runs.append((dst, bytearray()))
        runs[-1][1].extend(encode(t))
    pnt = b''.join(struct.pack('<H', active[t] | f) for t, f in cells)
    return active, runs, pnt


# SAT 8×16. Os dois pulsos percorrem arcos separados. Cada objeto permanece
# na mesma linha durante a troca de padrões, inclusive as células vazias.
START = [0, 56, 67, 77, 86, 96, 105, 114, 214, 222, 230, 238]
SLOTS = 92
LIMIT = 384
SPRITE_INK = (*INK[:13], 0, 15, 63)


def hands(art):
    result = []
    for sheet, centers, numbers in (
        ('selos', (202, 578, 962, 1344, 200, 581, 965, 1348), range(8)),
        ('ruptura', (194, 576, 958, 1341, 191, 574, 957, 1342), (1, 2, 3, 7))
    ):
        source = Image.open(art/(sheet+'.png')).convert('RGB')
        assert source.size == (1536, 1024)
        for k in numbers:
            cx = centers[k]
            w = 180 if k == 7 and sheet == 'ruptura' else 144
            bottom = (987 if sheet == 'selos' else 986) if k >= 4 else 480
            raw = source.crop((cx-w, bottom-432, cx+w, bottom))
            # Redução por cobertura de material. O verde da chave nunca
            # contribui para a cor de pele nas bordas.
            r, g, b = np.asarray(raw).astype(int).transpose(2, 0, 1)
            def cover(mask):
                plane = Image.fromarray(mask.astype('uint8')*255)
                return np.asarray(plane.resize((64,96), Image.Resampling.BOX))
            fg = g < r*1.08+15
            px = np.full((96,64), 11, np.uint8)
            px[cover((r>244) & (g>198))>80] = 12
            px[cover((r<220) & (g>56) & fg)>68] = 9
            px[cover((r>45) & (g<=56))>78] = 6
            px[cover((r>145) & (g<=56))>95] = 7
            px[cover((r<=45) & fg)>46] = 13
            px[cover(fg)<100] = 0
            # Único par vazio compartilhado por todas as margens transparentes.
            slots, data, lookup = [], bytearray(), {bytes(128): 2}
            base = 4 + len(result) % 2 * SLOTS
            for y in range(0, 96, 16):
                for x in range(0, 64, 8):
                    tile = px[y:y+16, x:x+8].tobytes()
                    if tile not in lookup:
                        lookup[tile] = base + len(data)//32
                        data.extend(encode(tile[:64]) + encode(tile[64:]))
                    slots.append(lookup[tile])
            result.append((base, bytes(data), slots, px))
    return result


def path(f):
    def curve(keys):
        for (t, a), (end, b) in zip(keys, keys[1:]):
            if f <= end:
                u = (f-t)/(end-t)
                return round(a+(b-a)*u*u*(3-2*u))
        return keys[-1][1]
    gap = curve([(0, 0), (223, 0), (234, 6), (245, 40)])
    if f < START[1]:
        gap = curve([(0, 44), (13, 39), (55, -7)])
    top = curve([(0, 124), (33, 98), (46, 104), (60, 97), (83, 114),
                 (99, 104), (115, 97), (124, 101), (155, 97), (172, 101),
                 (202, 97), (214, 102), (230, 96), (245, 111)])
    return gap, top


def pose(f, cuts, cels):
    if f >= cuts[6]:
        return sparks(f, cuts)
    c = max(i for i, start in enumerate(START) if f >= start)
    gap, top = path(f)
    out = [dict(x=96+i%8*8+(-gap if i%8 < 4 else gap),
                y=top+i//8*16, tile=t) for i, t in enumerate(cels[c][2])]
    # Sem nono sprite nas linhas das mãos. Mover a brasa no alto.
    for i, x in enumerate((21, 37, 51, 197, 211, 227)):
        out.append(dict(x=x, y=78-(f*(1+i%3)+i*17)%78, tile=0))
    return out


def schedule(pages, cuts, cels, spark):
    events, reports = {}, []
    def load(f, stop, dst, stream):
        for pos in range(0, len(stream), LIMIT):
            assert f < stop and f not in events and not VOICE <= f < cuts[5], (f,stop,dst)
            events[f] = dst+pos, stream[pos:pos+LIMIT]
            f += 1
        return f

    first = 4+2*SLOTS
    active, runs, pnt = layout(patterns(pages[0]), {}, first)
    assert len(runs) == 1
    initial = (encode(spark.tobytes()) + bytes(96) + cels[0][1]).ljust(first*32, b'\0')
    initial += bytes(runs[0][1]) + pnt
    for i, (base, data, slots, px) in enumerate(cels):
        assert len(data) <= SLOTS*32, (i,len(data))
        if i:
            load(START[i-1], START[i], base*32, data)
    reports.append(dict(cel='torso', resident=len(active), hands=[len(c[1])//32 for c in cels]))
    for idx, page in enumerate(pages[1:], 6):
        old = active
        if idx == 6:
            # Último par na página alta. Antecipar PNT e cauda da máscara
            # na folga do primeiro gesto. Liberar a página baixa só em f238.
            assert cels[-1][0] == 4+SLOTS
            old = dict(old)
            old.update({-i:i for i in range(4+SLOTS, first)})
        active, runs, pnt = layout(patterns(page), old, 4)
        if idx == 6:
            f = START[-1]
            spare = load(10, START[1], PNT[1], pnt)
            for dst, stream in runs:
                if dst < first*32:
                    f = load(f, cuts[idx], dst, stream)
                else:
                    spare = load(spare, START[1], dst, stream)
        else:
            f = cuts[idx-1]
            for dst, stream in runs + [(PNT[(idx-5)%2], pnt)]:
                f = load(f, cuts[idx], dst, stream)
        reports.append(dict(cel=NAMES[idx], resident=len(active),
                            simultaneous=len(set(active) | set(old)) + 4,
                            loaded=f-1, shown=cuts[idx]))
    return initial, events, reports


def exposure(frame, cuts):
    """Reflexo quente primeiro nas sombras, resposta nos olhos, ápice e cauda."""
    fire = frame - cuts[8]
    age = frame - cuts[5]
    heat = list(INK)
    if age >= 188:
        return bytes(16)
    if frame < 18:
        # Abrir primeiro a fenda dos olhos.
        heat = [0]*16 if frame < 6 else [0,0,0,0x15,0x15,0,1,0,0,1,6,6,0,11,15,63]
        heat[13:16] = INK[13:16]
        if frame >= 12:
            heat = [0,0,0x15,0x2a,0x2a,1,2,1,2,6,6,6,3,11,15,63]
            heat[13:16] = INK[13:16]
        heat[7] = heat[8] = heat[12] = heat[15] = 0
    elif age < 32:
        level = 0
        for pulse in (60, 88, 116, 145, 174, 199, cuts[5]):
            if 0 <= frame-pulse < 8:
                level = max(level, 2 if frame-pulse < 3 else 1)
        if frame >= VOICE:
            level = max(level, 1 if age < -16 else 2)
        if age >= 0:
            level = 3 if age < 6 else 2 if age < 16 else 1
        if level:
            heat[1:5] = ((0x15, 0x2A, 0x2F, 0x3F),
                         (0x06, 0x2A, 0x2F, 0x3F),
                         (0x07, 0x2F, 0x2F, 0x3F))[level - 1]
            heat[5:7] = (0x02, 0x03)
            if level >= 2:
                heat[14] = 0x2F
            if level == 3:
                heat[0] = 1
        # A luz sobe do centro branco às pontas.
        step = 0 if frame < 32 else 1 if frame < 60 else 2 if frame < 88 else 3
        if frame >= 116:
            step = (3, 4, 5, 4)[(frame//5) % 4]
        if age >= 0:
            step = 5
        ramp = ((0, 0, 0, 1), (0, 0, 1, 2), (0, 1, 2, 3),
                (1, 2, 7, 11), (2, 3, 11, 15), (3, 7, 15, 63))
        heat[7], heat[8], heat[12], heat[15] = ramp[step]
    elif age < 64:
        if age < 40:
            heat = [0]*16
            heat[13:16] = INK[13:16]
        elif age < 48:
            heat[12] = 0x06
            heat[11] = 0x01
        elif age < 56:
            heat[12] = 0x1B
            heat[11] = 0x06
    elif fire < 0:
        if age < 68:
            heat[0] = 1
            heat[12] = 0x3F
        if age > 82:
            heat[0] = 1 if age < 92 else 2
            heat[11:13] = (0x07, 0x0B)
    else:
        pulse = fire % 12
        if fire < 64:
            heat[0] = 0x03 if fire < 4 else 0x02 if pulse < 4 else 0x01
            heat[7] = 0x07 if pulse < 4 else 0x03
            heat[8] = 0x0B if pulse < 7 else 0x07
            heat[14] = 0x2F if pulse < 3 else 0x0F
        else:
            for i, ink in enumerate(INK):
                ramp = (0, 1, 2, 3, 7, 11, 15, 47, 63)
                level = ramp.index(ink) if ink in ramp else 4
                heat[i] = ramp[max(0, level - 1 - (fire-64)//4)]
    return bytes(heat)


def sparks(frame, cuts):
    """Seis faíscas arrancadas da prancha B, com arcos e fases independentes."""
    age = frame - cuts[5]
    sprites = []
    for i in range(6):
        if frame < 22 + i*6 or age > 186-i*2:
            continue
        speed = (2, 3, 2, 1, 2, 3)[i]
        t = (frame - 22 - i * 6) * speed + max(0, age) * 2
        y = 186 - t % 190
        x = (13, 24, 41, 208, 220, 238)[i]
        x += round(math.sin((frame + i*15)/9) * 7)
        if age >= 64:
            x += (1 if i < 3 else -1) * ((t % 190)//3)
        sprites.append(dict(x=x, y=max(y, 0), tile=0))
    return sprites


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def c_table(kind, name, data):
    return f'static const {kind} {name}[] = {{\n' + ''.join(
        '    ' + ','.join(map(str, data[i:i+16])) + ',\n'
        for i in range(0, len(data), 16)) + '};\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--art-a', type=Path, required=True)
    ap.add_argument('--art-b', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--first-bank', type=int, default=4)
    ap.add_argument('--voice-frames', type=int, default=90)
    args = ap.parse_args()
    out = args.out
    out.mkdir(exist_ok=True, parents=True)
    project = Path(__file__).resolve().parents[2]
    model = project/'data/source_art/sprite_studies/joe_musashi_shadow_dancer_sms'
    lineage = json.loads((model/'asset_lineage_record_concept_v1.json').read_text())
    reference = digest(model/lineage['asset'])
    if reference != lineage['owner_visual_review']['approved_artifact_sha256']:
        raise ValueError('Referência diverge do anexo aprovado')
    contract = json.loads(Path(__file__).with_name('autoria.json').read_text())
    if (contract['reference'] != reference or digest(args.art_a) != contract['art_a']
            or digest(args.art_b) != contract['art_b']):
        raise ValueError('Prancha sem vínculo com a edição do Concept Model Sheet')
    if args.voice_frames != 90 or args.first_bank != 4:
        raise ValueError('O contrato desta partitura requer 90 campos de voz e arte no banco 4')
    art = args.art_a.parent
    for layer, record in contract['layers'].items():
        if digest(art/(layer+'.png')) != record['sha256']:
            raise ValueError(layer)
    a, b = [Image.open(path).convert('RGB') for path in (art/'torso.png', args.art_b)]
    gestures = hands(art)
    pages = compose(a, b)
    cuts = [0, 32, 60, 88, 116] + [VOICE+args.voice_frames+32*i for i in range(5)]
    total = cuts[5]+194
    # A ponta isolada da chama esquerda fornece a silhueta do sprite.
    spark = indexed(b.crop((562, 843, 619, 912)), (8, 8))
    initial, events, reports = schedule(pages, cuts, gestures, spark)
    pages[0].save(out/'torso.png')
    # Exposições autorais para os recortes, antes da luz transitória.
    keyframes = []
    for f in cuts[:6]:
        key = pages[0].convert('RGB')
        k = max(i for i, t in enumerate(START) if f >= t)
        hand = Image.fromarray(gestures[k][3])
        hand.putpalette(rgb_palette(SPRITE_INK))
        gap, top = path(f)
        for start, x in [(0, 96-gap), (32, 128+gap)]:
            half = hand.crop((start, 0, start+32, 96))
            key.paste(half.convert('RGB'), (x, top), half.point([0]+[255]*255, mode='L'))
        keyframes.append(key)
    pages = keyframes + pages[1:]
    speech = bytearray()
    stream = bytearray(initial)
    banks, offsets, counts = [], [], []
    previews = Image.new('RGB', (768, 768))
    cels = []
    for i, (page, name) in enumerate(zip(pages, NAMES)):
        file = out/f'{name}.png'
        page.save(file, bits=8)
        previews.paste(page.convert('RGB'), (i % 3 * 256, i // 3 * 192))
        cels.append(dict(path=file.name, sha256=digest(file)))
    previews.save(out/'estudo.png')
    spark.save(out/'faisca.png', transparency=0, bits=8)
    for f in range(total):
        dst, payload = events.get(f, (0, b''))
        poses = pose(f, cuts, gestures)
        y = bytes((p['y']-1) & 255 for p in poses).ljust(55, b'\xd0')
        xt = bytes(v for p in poses for v in (p['x'], p['tile'])).ljust(108, b'\0')
        current = max(i for i, cut in enumerate(cuts) if f >= cut)
        packet = (struct.pack('<HHB', dst, len(payload), 0xfd if current >= 6 and current%2 == 0 else 0xff)
                  + exposure(f, cuts) + y + xt + payload)
        if VOICE < f < cuts[5]:
            assert not payload and xt == held
            speech.extend(exposure(f, cuts) + y[:48:8] + y[48:54])
        if f == VOICE:
            held = xt
        if len(stream)%16384 + len(packet) > 16384:
            stream.extend(b'\xff' * (-len(stream) % 16384))
        banks.append(args.first_bank + len(stream)//16384)
        offsets.append(0x8000 + len(stream)%16384)
        stream.extend(packet)
        counts.append(70 if VOICE < f < cuts[5] else len(payload) + 179)
    stream.extend(b'\xff' * (-len(stream) % 16384))
    (out/'voz-vdp.bin').write_bytes(speech)
    binpath = out/'ritual_visual.bin'
    binpath.write_bytes(stream)
    header = f'''#include <stdint.h>
#include "SMSlib.h"
#define RITUAL_TOTAL {total}
#define RITUAL_VOICE_START {VOICE}
#define RITUAL_INIT_BANK {args.first_bank}
#define RITUAL_INIT_SIZE {len(initial)-1536}
'''
    header += c_table('uint8_t', 'ritual_ink', SPRITE_INK)
    header += c_table('uint8_t', 'ritual_banks', banks)
    header += c_table('uint16_t', 'ritual_offsets', offsets)
    header += '#include "ritual_visual.inc"\n'
    (out/'ritual_visual.h').write_text(header)
    timing = dict(schema='sms_cutscene_timing_v1', total_frames=total,
                  events=[dict(id=n, frame=f) for n, f in zip(NAMES, cuts)]
                         + [dict(id='voz', frame=VOICE)],
                  relations=[{'from':'voz', 'to':'romper',
                              'gap':[args.voice_frames, args.voice_frames]},
                             {'from':'grito', 'to':'onda', 'gap':[32, 32]}],
                  regions=[dict(id='olhar', reference=cels[0], comparisons=cels[1:6],
                                box=[96, 48, 160, 72], expect='equal'),
                           dict(id='maos', reference=cels[0], comparisons=cels[1:6],
                                box=[48, 80, 208, 160], expect='changes')])
    (out/'marcas.json').write_text(json.dumps(timing, indent=2))
    data = dict(sha256=digest(binpath), first_bank=args.first_bank,
                banks=len(stream)//16384, frames=total, cuts=cuts,
                reference=reference, art_a=digest(args.art_a), art_b=digest(args.art_b),
                ink=SPRITE_INK, pages=reports, gestures=START, vram_cram_peak=max(counts),
                voice_peak=max(counts[VOICE:cuts[5]]), sat_max=54)
    (out/'visual.json').write_text(json.dumps(data, indent=2))
    print(json.dumps(data))


if __name__ == '__main__':
    main()
