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
    poses = [np.asarray(Image.open(out/f'{name}.png')) for name in ['torso', *NAMES[6:]]]
    for f, (bank, offset) in enumerate(zip(banks, offsets)):
        start = (bank-report['first_bank'])*16384 + offset - 0x8000
        dst, count, r2 = struct.unpack_from('<HHB', rom, start)
        assert 0x8000 <= offset <= 0xc000-count-184, f
        vram[dst:dst+count] = rom[start+184:start+184+count]
        assert r2 in (0xfd, 0xff)
        pnt = PNT[r2 == 0xfd]
        entries = np.frombuffer(vram, '<u2', 768, pnt)
        assert np.all((entries & 0xf800) == 0), f
        assert np.all((entries & 0x1ff) < 384), f
        tiles = decode(vram[:0x3000])
        cells = tiles[entries & 0x1ff]
        hf, vf = (entries & 512) > 0, (entries & 1024) > 0
        cells[hf] = cells[hf, :, ::-1]
        cells[vf] = cells[vf, ::-1, :]
        plane = cells.reshape(24, 32, 8, 8).transpose(0, 2, 1, 3).reshape(192, 256)
        current = max(i for i, cut in enumerate(report['cuts']) if f >= cut)
        assert np.array_equal(plane, poses[max(0,current-5)]), f
        result = palette(rom[start+5:start+21])[plane]
        ys, xt = rom[start+21:start+76], rom[start+76:start+184]
        if proof and f == 124:
            Image.fromarray(result).save(out/'fundo-124.png')
            overlay = np.zeros((192, 256, 4), np.uint8)
        live = ys.index(208)
        assert live <= 64 and len(ys[live:].strip(b'\xd0')) == 0
        lines = np.zeros(256)
        for i in reversed(range(live)):
            y = (ys[i]+1) & 255
            x, tile = xt[2*i:2*i+2]
            assert tile%2 == 0
            lines[y:y+16] += 1
            assert lines.max() <= 8
            cropped = result[y:y+16, x:x+8]
            patch = tiles[tile:tile+2].reshape(16,8)[:cropped.shape[0], :cropped.shape[1]]
            cropped[patch != 0] = ink[patch[patch != 0]]
            if proof and f == 124:
                sprite = overlay[y:y+16, x:x+8]
                sprite[patch != 0, :3] = ink[patch[patch != 0]]
                sprite[patch != 0, 3] = 255
        if proof and f == 124:
            Image.fromarray(overlay).save(out/'atuacao-124.png')
            Image.fromarray(result).save(out/'montagem-124.png')
            checklist(out, rom[start+5:start+21], report['ink'], overlay)
        yield result


def checklist(out, colors, ink, overlay):
    root = Path(__file__).resolve().parents[2]

    def ref(path):
        return {'path': str(path.resolve().relative_to(root)), 'sha256': digest(path)}

    plan = ref(Path(__file__).with_name('plano.md'))
    y, x = map(int, np.argwhere((overlay[:, :, 0] == 255) &
                              (overlay[:, :, 1] == 170))[0])
    axes = {
        'palette_before_art': 'Conferir faixa amarela e branco da ficha anexada.',
        'material_shadow_flow_coherence': 'Inspecionar dobra no limite das mangas.',
        'semantic_palette_role_confinement': 'Testar luz da chama junto à gola.',
        'pixel_clusters': 'Rever contornos dos dedos e costuras.',
        'native_size_readability': 'Conferir a leitura dos doze desenhos a 1×.',
        'layered_motion': 'Conferir os pulsos e as faíscas durante a voz.',
    }
    proof = dict(
        mode='new_art', authorship_plan=plan, motion_plan=ref(out/'marcas.json'),
        p0=sorted(set(colors)), p1_opaque=sorted(set(ink[1:])),
        background=ref(out/'fundo-124.png'),
        foreground=[dict(id='atuacao', origin=[0, 0], plane='sprite',
                         **ref(out/'atuacao-124.png'))],
        flat_samples=[
            dict(layer='background', material='capuz', box=[120, 27, 136, 34], cram=63),
            dict(layer='background', material='pele', box=[109, 70, 110, 71], cram=27),
            dict(layer='atuacao', material='mao', box=[x, y, x+1, y+1], cram=27),
        ])
    manifest = dict(
        schema='sms_art_review_checklist_v1', asset_id='ritual_124',
        producer='piloto_ritual', asset=dict(kind='sms_cel_cutscene',
                                             **ref(out/'montagem-124.png')),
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
    marks = (0, 12, 28, 32, 60, 88, 116, 124, 174, 208, 214, 246, 262, 278, 303,
             310, 319, 342, 379, 402)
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
