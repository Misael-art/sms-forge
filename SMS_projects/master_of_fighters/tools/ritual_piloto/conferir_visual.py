"""Reconstrói cada exposição da saída empacotada e confronta os PNGs.

Este teste cobre residência, ordem de apresentação e resolução das paletas.
Não emula o processador, o VDP nem os prazos. Com --rgb24 também coteja
capturas sem cabeçalho em sequência a partir do primeiro campo identificado.
"""
import argparse
import json
import re
import struct
from pathlib import Path

import numpy as np
from PIL import Image

from tempo import EYES
from pack_ritual import NAMES, PNT, digest, rgb_palette


def decode(tiles):
    raw = np.frombuffer(tiles, np.uint8).reshape(-1, 8, 4)
    expanded = np.unpackbits(raw[:, :, :, None], axis=3)
    return (expanded << np.arange(4, dtype=np.uint8)[None, None, :, None]).sum(
        axis=2, dtype=np.uint8)


def palette(colors):
    return np.frombuffer(rgb_palette(colors), np.uint8).reshape(-1, 3)


def playback(out, proof=False):
    report = json.loads((out/'visual.json').read_text())
    stream = out/'ritual_visual.bin'
    assert digest(stream) == report['sha256']
    rom = stream.read_bytes()
    header = (out/'ritual_visual.h').read_text()

    def array(name):
        block = re.search(rf'{name}\[\] = \{{([^}}]+)\}}', header)[1]
        return [int(v) for v in re.findall(r'\d+', block)]

    ink = palette(array('ritual_ink'))
    init = int(re.search(r'RITUAL_INIT_SIZE (\d+)', header)[1])
    vram = bytearray(16384)
    vram[:init] = rom[:init]
    vram[0x3800:0x3e00] = rom[init:init+1536]
    banks, offsets = array('ritual_banks'), array('ritual_offsets')
    assert len(banks) == len(offsets) == report['frames']
    eyes = np.asarray(Image.open(out/"olhos.png"))
    poses = [np.asarray(Image.open(out/f'{name}.png')) for name in NAMES]
    for f, (bank, offset) in enumerate(zip(banks, offsets)):
        start = (bank-report['first_bank'])*16384 + offset - 0x8000
        dst, count, r2 = struct.unpack_from('<HHB', rom, start)
        assert 0x8000 <= offset <= 0xc000-count-40, f
        vram[dst:dst+count] = rom[start+40:start+40+count]
        assert r2 in (0xfd, 0xff)
        pnt = PNT[r2 == 0xfd]
        entries = np.frombuffer(vram, '<u2', 768, pnt)
        close = EYES[0] <= f < EYES[1]
        expect = np.zeros(768, dtype=np.uint16)
        if close:
            expect[:192] = expect[512:] = 0x800
        assert np.array_equal(entries & 0xf800, expect), f
        assert np.all((entries & 0x1ff) < 384), f
        tiles = decode(vram[:0x3000])
        cells = tiles[entries & 0x1ff]
        hf, vf = (entries & 512) > 0, (entries & 1024) > 0
        cells[hf] = cells[hf, :, ::-1]
        cells[vf] = cells[vf, ::-1, :]
        plane = cells.reshape(24, 32, 8, 8).transpose(0, 2, 1, 3).reshape(192, 256)
        current = max(i for i, cut in enumerate(report['cuts']) if f >= cut)
        assert np.array_equal(plane, eyes if close else poses[current]), f
        result = palette(rom[start+5:start+21])[plane]
        if close:
            result[:48] = ink[plane[:48]]
            result[128:] = ink[plane[128:]]
        ys, xt = rom[start+21:start+28], rom[start+28:start+40]
        if proof and f == 184:
            Image.fromarray(result).save(out/'fundo-184.png')
            overlay = np.zeros((192, 256, 4), np.uint8)
        assert ys.index(208) <= 6 and not ys[ys.index(208):].strip(b"\xd0")
        for i in reversed(range(ys.index(208))):
            y = (ys[i]+1) & 255
            x, tile = xt[2*i:2*i+2]
            cropped = result[y:y+8, x:x+8]
            patch = tiles[tile, :cropped.shape[0], :cropped.shape[1]]
            cropped[patch != 0] = ink[patch[patch != 0]]
            if proof and f == 184:
                sprite = overlay[y:y+8, x:x+8]
                sprite[patch != 0, :3] = ink[patch[patch != 0]]
                sprite[patch != 0, 3] = 255
        if proof and f == 184:
            Image.fromarray(overlay).save(out/'faiscas-184.png')
            Image.fromarray(result).save(out/'montagem-184.png')
            checklist(out, rom[start+5:start+21], array('ritual_ink'), overlay)
        yield result


def checklist(out, colors, ink, overlay):
    root = Path(__file__).resolve().parents[2]

    def ref(path):
        return {'path': str(path.resolve().relative_to(root)), 'sha256': digest(path)}

    plan = ref(Path(__file__).with_name('plano.md'))
    y, x = map(int, np.argwhere((overlay[:, :, 0] == 255) &
                              (overlay[:, :, 3] == 255))[0])
    axes = {
        'palette_before_art': 'Conferir faixa amarela e branco da ficha anexada.',
        'material_shadow_flow_coherence': 'Inspecionar dobra no limite das mangas.',
        'semantic_palette_role_confinement': 'Testar luz da chama junto à gola.',
        'pixel_clusters': 'Rever contornos dos dedos e costuras.',
        'native_size_readability': 'Conferir a leitura dos seis gestos a 1×.',
        'layered_motion': 'Conferir a subida das faíscas durante a voz.',
    }
    proof = dict(
        mode='new_art', authorship_plan=plan, motion_plan=ref(out/'marcas.json'),
        p0=sorted(set(colors)), p1_opaque=sorted(set(ink[1:])),
        background=ref(out/'fundo-184.png'),
        foreground=[dict(id='faiscas', origin=[0, 0], plane='sprite',
                         **ref(out/'faiscas-184.png'))],
        flat_samples=[
            dict(layer='background', material='capuz', box=[120, 27, 136, 34], cram=63),
            dict(layer='background', material='pele', box=[119, 145, 133, 146], cram=27),
            dict(layer='faiscas', material='brasa', box=[x, y, x+1, y+1], cram=3),
        ])
    manifest = dict(
        schema='sms_art_review_checklist_v1', asset_id='ritual_184',
        producer='piloto_ritual', asset=dict(kind='sms_cel_cutscene',
                                             **ref(out/'montagem-184.png')),
        source_evidence=ref(out/'visual.json'), required_characters=['shinobi'],
        required_axes=list(axes), cutscene_cel=proof,
        independent_review={'status':'pending'}, owner_approval={'approved':False},
        characters=[dict(id='shinobi', references=[plan], observed_defects=[],
                         revision_notes=['Dourado isolado e fogo nas margens.'],
                         review_axes={a:dict(status='pending', note=n)
                                      for a, n in axes.items()})])
    (out/'revisao-cel.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('out', type=Path)
    ap.add_argument('--rgb24', type=Path)
    ap.add_argument('--primeiro', type=int, default=0)
    args = ap.parse_args()
    data = np.memmap(args.rgb24, dtype=np.uint8, mode='r').reshape(
        -1, 192, 256, 3) if args.rgb24 else None
    marks = (184, 204, 258, 274, 297, 303, 310, 315, 327, 341, 358, 372,
             379, 390, 399, 415, 428, 442, 447, 486)
    sheet = Image.new('RGB', (1024, 960))
    for f, pixels in enumerate(playback(args.out, proof=True)):
        if data is not None and not np.array_equal(pixels, data[args.primeiro+f]):
            raise ValueError(f'Captura difere do campo previsto {f}')
        if f in marks:
            i = marks.index(f)
            sheet.paste(Image.fromarray(pixels), (256*(i%4), 192*(i//4)))
    sheet.save(args.out/'exposicoes.png')
    print(f'{f+1} campos reconstruídos. Captura comparada: {args.rgb24 or "não"}')


if __name__ == '__main__':
    main()
