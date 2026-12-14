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
from tempo import (CUTS, CALL, CRY, EYES, LENGTH, TOTAL, VOICES, speaking,
                   MASK, IMPACT, RISE, CLEAR, COALS, FRONT)
NAMES = ('abrir', 'juntar', 'selar', 'trancar', 'erguer', 'romper',
         'mascara', 'grito', 'mandibula', 'rugido',
         *(f'calor-{i}' for i in range(len(COALS))),
         *(f'frente-{i}' for i in range(len(FRONT))), 'onda', 'brasa')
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
    if a.size != (1536, 1024) or b.size != (1254, 1254):
        raise ValueError('Confira a prancha e os recortes de autoria')
    pages = []
    # Os reflexos da mesma chama cobrem a borda da manga. Os índices
    # da chama são independentes de pele, tecido e metal durante a fala.
    edge = indexed(b.crop((113, 627, 541, 1254)), (32, 80))
    edge = edge.point([0 if not k else 7 if k <= 7 else 8 if k <= 11 else 12
                       if k < 15 else 15 for k in range(256)])
    for i in range(6):
        x, y = i % 3 * 512, i // 3 * 512
        body = indexed(a.crop((x+3, y+3, x+509, y+509)), (176, 176))
        pix = np.array(body)
        # Isolar a faixa da testa, dourada à luz de base e branca no selo.
        brow = pix[27:48, 56:120]
        brow[(brow == 13) | (brow == 14) | (brow == 8)] = 14
        pix[pix == 15] = 4
        pix[pix == 12] = 3
        pix[pix == 7] = 6
        pix[pix == 8] = 11
        body.frombytes(pix.tobytes())
        page = cel()
        page.paste(body, (40, 16))
        page.paste(ImageOps.mirror(body.crop((0, 0, 88, 176))), (128, 16))
        if i in (3, 4):
            page.paste(body.crop((64, 96, 112, 144)), (104, 112))
        if i:
            page.paste(pages[0].crop((0, 0, 256, 80)), (0, 0))
        if i in (2, 3, 4):
            for box in ((0, 80, 72, 136), (184, 80, 256, 136)):
                page.paste(pages[1].crop(box), box)
        if i == 4:
            raised = page.crop((104, 80, 152, 144))
            page = pages[3].copy()
            page.paste(raised, (104, 80))
        # Deixar a manga desaparecer sob a luz da borda, mantendo a mão.
        pixels = np.array(page)
        for x0 in (40, 208):
            band = pixels[108:, x0:x0+8]
            band[band == 4] = 2
            band[band == 3] = 1
        page.frombytes(pixels.tobytes())
        for x0, fx in ((16, edge), (208, ImageOps.mirror(edge))):
            page.paste(fx, (x0, 112), fx.convert('L').point(lambda v: 255 if v else 0))
        pages.append(page)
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
            page.paste(pages[8].crop((0, 0, 64, 192)), (0, 0))
            page.paste(pages[8].crop((64, 0, 128, 192)), (192, 0))
        pages.append(page)
    return invocation(pages)


def invocation(pages):
    """Articular a mandíbula e compor as duas chamas da prancha B."""
    from scipy.ndimage import label
    mask, flame, embers = pages[7:10]
    staged = pages[:7]
    # Reposicionar só a peça inferior, em passos inteiros de mapa.
    # A arcada superior, olhos e chifres continuam no eixo de grito.
    for step in (16, 8, 0):
        jaw = cel()
        jaw.paste(mask.crop((0, 0, 256, 120)), (0, 0))
        jaw.paste(mask.crop((0, 120+step, 256, 192)), (0, 120))
        staged.append(jaw)

    # O vazio entre as presas isola a luz da garganta do esmalte.
    stone = np.asarray(mask)
    components, _ = label(stone == 0)
    throat = components == components[133, 128]
    assert throat.sum() == 1774 and not throat[0, 0]
    for i, top in enumerate((132, 116, 94, 106, 120, 98)):
        source = flame if i % 2 == 0 else embers
        plume = cel()
        plume.paste(source.crop((64, 0, 128, 192)), (96, top))
        page = mask.copy()
        page.frombytes(np.where(throat, np.asarray(plume), stone).tobytes())
        staged.append(page)

    # A borda da própria labareda recorta a cerâmica. O desenho já
    # consumido sai por baixo, sem expor a máscara entre as chamas.
    # A cerâmica recua sem escurecer os tons de fogo por acidente.
    shade = np.array([0,1,2,3,14,5,6,7,8,9,10,13,14,13,14,15], dtype=np.uint8)
    for top in (168, 144, 120, 96, 80, 64, 48, 32, 16):
        layer = cel()
        layer.paste(flame, (0, top))
        fg = shade[np.asarray(layer)]
        page = mask.copy()
        bg = stone.copy()
        if top >= 96:
            bg[throat] = np.asarray(staged[len(COALS)+9])[throat]
        bg[top+56:] = 0
        page.frombytes(np.where(fg, fg, bg).tobytes())
        staged.append(page)
    return staged + [flame, embers]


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


def layout(cells, old):
    """Os padrões da página ativa ficam protegidos até a próxima publicação."""
    current = dict.fromkeys(t for t, _ in cells)
    used = set(old.values())
    free = []
    for k in range(1, 384):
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


def gaze(art, pose):
    """Ampliar o recorte original, mantendo a junta das mãos em penumbra."""
    page = pose.copy()
    # Reutilizar os tiles do ator sob uma segunda paleta, com um único
    # recorte de dez linhas. O brilho da pupila fica isolado no índice 15.
    eye = indexed(art.crop((164, 102, 348, 164)), (256, 80))
    px = np.array(eye)
    px[(px == 14) | (px == 8)] = 13
    px[(px == 4) | (px == 12)] = 3
    px[0:24][px[0:24] == 15] = 3
    eye.frombytes(px.tobytes())
    eye.paste(ImageOps.mirror(eye.crop((0,0,128,80))), (128,0))
    page.paste(eye, (0, 48))
    return page


def gaze_light(f):
    p = list(INK)
    p[9:13] = [6, 7, 27, 47]
    p[13:16] = [15, 15, 63]
    age = min(f-EYES[0], EYES[1]-1-f)
    if age < 2:
        p = [0 if not v else 3 if v < 7 else 11 if v < 15 else 63 for v in p]
    elif age < 5:
        p[3] = 47
    elif 110 <= f < 116 or 130 <= f < 137:
        p[13] = 47
        p[15] = 63
        p[3] = 42
    else:
        p[15] = 47
    return bytes(p)


def schedule(pages, cuts, close):
    events = {}
    reports = []
    active = {}
    for idx, page in enumerate(pages):
        if idx == 4:
            # A4 segue intacta em 3000h. O recorte usa a paleta de
            # sprites fora dos olhos e a de fundo no miolo.
            gaze_set, extra, close_map = layout(patterns(close), active)
            rows = np.frombuffer(close_map, '<u2').copy().reshape(24,32)
            rows[:6] |= 0x800
            rows[16:] |= 0x800
            extra.append((PNT[0], rows.tobytes()))
            f = cuts[3]
            for address, stream in extra:
                for pos in range(0, len(stream), 384):
                    events[f] = address + pos, bytes(stream[pos:pos+384])
                    f += 1
            assert f <= EYES[0], f
            reports.append(dict(cel='olhos', resident=len(gaze_set),
                                simultaneous=len(set(gaze_set)|set(active))+1,
                                loaded=f-1, shown=EYES[0]))
        old = active
        active, runs, pnt = layout(patterns(page), old)
        if not idx:
            initial = bytes(runs[0][1]) + pnt
            continue
        runs.append((PNT[idx % 2], pnt))
        f = {4:EYES[1], 6:CRY+LENGTH}.get(idx, cuts[idx-1])
        for dst, stream in runs:
            pos = 0
            while pos < len(stream):
                n = 512 if dst in PNT and idx >= 7 else 384
                assert not speaking(f) and f not in events, f
                events[f] = dst + pos, bytes(stream[pos:pos+n])
                pos += n
                f += 1
        reports.append(dict(cel=NAMES[idx], resident=len(active),
                            simultaneous=len(set(active) | set(old)) + 1,
                            requested={4:EYES[1], 6:CRY+LENGTH}.get(idx, cuts[idx-1]), loaded=f-1, shown=cuts[idx]))
        if f > cuts[idx]:
            raise ValueError(f'{NAMES[idx]} requer {f-cuts[idx]} campos adicionais')
    return initial, events, reports


def exposure(frame, cuts):
    """Reflexo quente primeiro nas sombras, resposta nos olhos, ápice e cauda."""
    if EYES[0] <= frame < EYES[1]:
        return gaze_light(frame)
    fire = frame - CLEAR
    age = frame - (cuts[6]-32)
    heat = list(INK)
    if frame >= TOTAL-6:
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
        for pulse in (44, 66, 150, 162, 184, 202, 216, 236):
            if 0 <= frame-pulse < 8:
                level = max(level, 2 if frame-pulse < 3 else 1)
        if frame >= CRY:
            level = max(level, 1 if age < -16 else 2)
        if cuts[5] <= frame < cuts[5]+5:
            level = 3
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
    elif frame < IMPACT:
        hold = frame - MASK
        if hold < 8:
            heat = [0]*16
            heat[13:16] = INK[13:16]
        elif hold < 16:
            heat[12], heat[11] = 6, 1
        elif hold < 24:
            heat[12], heat[11] = 27, 6
        elif hold >= 40:
            heat[14], heat[12] = 63, 27
    elif frame < CLEAR:
        age = frame - IMPACT
        # Centelha inicial, resposta das presas e luz atrás dos olhos.
        if age < 3:
            heat[0], heat[6], heat[7], heat[11], heat[12] = 3, 7, 11, 47, 63
        elif age < 10:
            heat[0], heat[12] = 1, 63
        elif age < 24:
            heat[12] = 47
        elif frame < RISE:
            band = (age-24)//4 % 6
            heat[12] = (47, 63, 63, 47, 47, 27)[band]
            heat[7] = (3, 7, 7, 3, 3, 3)[band]
            heat[8] = (7, 11, 15, 11, 7, 7)[band]
            heat[15] = (63, 63, 47, 47, 63, 63)[band]
        else:
            k = min(5, (frame-RISE)//12)
            heat[12] = (47, 47, 27, 11, 7, 2)[k]
            heat[4] = (63, 63, 47, 27, 11, 6)[k]
            heat[1], heat[2] = (1, 6)
            heat[5] = 1 if k < 5 else 0
            heat[11] = (27, 11, 7, 6, 3, 1)[k]
            heat[6] = (2, 2, 3, 2, 1, 1)[k]
            heat[8] = 11 if frame%8 < 4 else 7
            heat[14] = 47 if frame%8 < 4 else 15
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
    age = frame - (cuts[6]-32)
    sprites = []
    for i in range(6):
        if frame < 22 + i*6 or frame > TOTAL-8-i*2:
            continue
        speed = (2, 3, 2, 1, 2, 3)[i]
        t = (frame - 22 - i * 6) * speed + max(0, age) * 2
        y = 186 - t % 190
        x = (13, 24, 41, 208, 220, 238)[i]
        x += round(math.sin((frame + i*15)/9) * 7)
        if speaking(frame):
            x = (13, 24, 41, 208, 220, 238)[i]
        if IMPACT <= frame < CLEAR:
            # Rajadas saem da boca, abrindo o leque e subindo no remanso.
            u = (frame-IMPACT+i*5)%31
            d = (2*u + u*u//16)
            x = 124 + (1 if i%2 else -1)*d
            y = 136 - u*(i//2+1) - u*u//24
        elif frame >= CLEAR:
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
    ap.add_argument('--first-bank', type=int, default=5)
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
    assert args.first_bank == 5
    a, b = [Image.open(path).convert('RGB') for path in (args.art_a, args.art_b)]
    pages = compose(a, b)
    cuts, total = CUTS, TOTAL
    close = gaze(a, pages[3])
    close.save(out/'olhos.png', bits=8)
    initial, events, reports = schedule(pages, cuts, close)
    speech = {k:bytearray() for k in VOICES}
    # A ponta isolada da chama esquerda fornece a silhueta do sprite.
    spark = indexed(b.crop((562, 843, 619, 912)), (8, 8))
    initial = encode(spark.tobytes()) + initial
    stream = bytearray(initial)
    banks, offsets, counts = [], [], []
    assert len(pages) == len(NAMES) == len(cuts)
    previews = Image.new('RGB', (768, 192*((len(pages)+2)//3)))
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
        poses = sparks(f, cuts)
        y = bytes((p['y']-1) & 255 for p in poses).ljust(7, b'\xd0')
        xt = bytes(v for p in poses for v in (p['x'], p['tile'])).ljust(12, b'\0')
        current = max(i for i, cut in enumerate(cuts) if f >= cut)
        r2 = 0xff if EYES[0] <= f < EYES[1] or current%2 == 0 else 0xfd
        for k in VOICES:
            if k == f:
                held = xt
            if k < f < k+LENGTH:
                assert not payload and xt == held and y[-1] == 208
                speech[k].extend(bytes([r2])+exposure(f,cuts)+y[:6])
        packet = (struct.pack('<HHB', dst, len(payload), r2)
                  + exposure(f, cuts) + y + xt + payload)
        if len(stream)%16384 + len(packet) > 16384:
            stream.extend(b'\xff' * (-len(stream) % 16384))
        banks.append(args.first_bank + len(stream)//16384)
        offsets.append(0x8000 + len(stream)%16384)
        stream.extend(packet)
        counts.append(len(payload) + 35)
    stream.extend(b'\xff' * (-len(stream) % 16384))
    for k, track in speech.items():
        (out/f'voz-{k}.bin').write_bytes(track)
    binpath = out/'ritual_visual.bin'
    binpath.write_bytes(stream)
    header = f'''#include <stdint.h>
#include "SMSlib.h"
#define RITUAL_TOTAL {total}
#define RITUAL_CALL {CALL}
#define RITUAL_CRY {CRY}
#define RITUAL_LENGTH {LENGTH}
#define RITUAL_INIT_BANK {args.first_bank}
#define RITUAL_INIT_SIZE {len(initial)-1536}
'''
    header += c_table('uint8_t', 'ritual_ink', [0,0,1,1,1,0,1,3,3,1,1,1,3,1,2,7])
    header += c_table('uint8_t', 'ritual_banks', banks)
    header += c_table('uint16_t', 'ritual_offsets', offsets)
    header += '#include "ritual_visual.inc"\n'
    (out/'ritual_visual.h').write_text(header)
    timing = dict(schema='sms_cutscene_timing_v1', total_frames=total,
                  events=[dict(id=n, frame=f) for n, f in zip(NAMES, cuts)]
                         + [dict(id='chamar', frame=CALL), dict(id='voz', frame=CRY),
                            dict(id='olhos', frame=EYES[0]), dict(id='volta', frame=EYES[1])],
                  relations=[{'from':'voz', 'to':'romper',
                              'gap':[18,18]},
                             {'from':'grito', 'to':'onda', 'gap':[CLEAR-IMPACT, CLEAR-IMPACT]}],
                  regions=[dict(id='olhar', reference=cels[0], comparisons=cels[1:6],
                                box=[96, 48, 160, 72], expect='equal'),
                           dict(id='maos', reference=cels[0], comparisons=cels[1:6],
                                box=[48, 80, 208, 160], expect='changes')])
    (out/'marcas.json').write_text(json.dumps(timing, indent=2))
    data = dict(sha256=digest(binpath), first_bank=args.first_bank,
                banks=len(stream)//16384, frames=total, cuts=cuts,
                reference=reference, art_a=digest(args.art_a), art_b=digest(args.art_b),
                ink=INK, pages=reports, vram_cram_peak=max(counts),
                voice_peak=max(n for i,n in enumerate(counts) if speaking(i)), sat_max=6)
    (out/'visual.json').write_text(json.dumps(data, indent=2))
    print(json.dumps(data))


if __name__ == '__main__':
    main()
