"""Repack the approved Algol stream, Palma score and title map from local sources."""
from pathlib import Path
from hashlib import sha256
import json
import struct
import sys

P = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(P / "tools"))
from pack_alis_matchup import recording_frames, score

D = P / "out/diagnostics"
OUT = D / "official_v005"
ARCHIVES = P.parents[1] / ".runtime/downloads"
FM = "fa8285d81ccbfba39daefec797b31caf00efd880ebf55234647984d1785e3033"
PSG = "0506ee3dfb98c69a30b09b0d456560990660998ce32a0827134a0f37abdfd849"
CINE = "947ba8687f5c944e494d9ac8981b1b05934590060dcae3027f41b1b665dcec91"
BANK = 16384


def title_fm():
    frames, loop, init = recording_frames(ARCHIVES, "FM", "Title Screen", FM)
    tail = frames.pop()
    assert loop == 0 and len(frames) == 1632
    # Tick zero shares the chip reset. Repeat its musical part only at the seam.
    data = bytearray()
    def packet(delay, regs):
        assert len(regs) % 2 == 0
        data.extend((delay, len(regs) // 2))
        data.extend(regs)
    times = [i for i, regs in enumerate(frames) if regs]
    assert times[0] == 0
    packet(times[1], init + frames[0])
    repeat = len(data)
    for a, b in zip(times[1:], times[2:] + [len(frames)]):
        packet(b-a, frames[a])
    packet(times[1], tail + frames[0])
    packet(0, b"")
    # Decode the actual packets through two seams, checking all register writes.
    cursor = wait = 0
    for k in range(2*len(frames)+1):
        observed = bytearray()
        if not wait:
            while True:
                wait, n = data[cursor:cursor+2]
                cursor += 2
                observed += data[cursor:cursor+2*n]
                cursor += 2*n
                if wait:
                    break
                cursor = repeat
        wait -= 1
        i = k % len(frames)
        assert observed == (init if not k else tail if not i else b"") + frames[i]
    return data, repeat


def main():
    OUT.mkdir(exist_ok=True)
    cine = (D/"algol_sms04/cine.bin").read_bytes()
    assert len(cine) == 49*BANK and sha256(cine).hexdigest() == CINE
    magic = (D/"alis_combate_r8_v2/magic/magic.bin").read_bytes()
    assert len(magic) == 19*BANK
    fm, offset = title_fm()
    psg, _, info = score(ARCHIVES, "PSG", "Title", PSG, startup_phase=True)
    assert len(fm)+len(psg) <= BANK and info["frames"] == 1632
    music = fm + psg
    (OUT/"palma.bin").write_bytes(music.ljust(BANK,b"\xff"))
    # makesms accepts eight merge ranges. Concatenate adjacent banks before
    # invoking it, otherwise the ninth range can be skipped with exit code 0.
    (OUT/"palma-magic.bin").write_bytes(music.ljust(BANK,b"\xff")+magic[2*BANK:])
    grid = (D/"fighters_select_r3/opening-grid.bin").read_bytes()
    assert len(grid)==79*BANK
    (OUT/"opening-algol.bin").write_bytes(grid+cine)
    (OUT/"palma.h").write_text(f"#define MOF_ALGOL_DATA 188u\n#define PALMA_BANK 42u\n#define PALMA_LOOP {32768+offset}u\n"
                               f"#define PALMA_PSG {32768+len(fm)}u\n")
    with (D/"fighters_select_r3/opening-grid.bin").open("rb") as src:
        src.seek((144-109)*BANK)
        page = src.read(BANK)
    start = 18 + int.from_bytes(page[:2],"little") + 14*64
    rows = page[start:start+640]
    blank = rows[4*64:5*64]
    assert blank == struct.pack("<H",0x94a)*32
    (OUT/"title_rows.h").write_text("static const uint8_t title_rows[]={\n" +
        "".join(",".join(map(str,row))+",\n" for row in struct.iter_unpack("32B", blank*9+rows))+"};\n")
    manifest = json.loads((P/".mddev/alis_v004_build.json").read_text())
    c = manifest["toolchain"]
    c["defines"]["MOF_ALGOL_OFFICIAL"] = c["defines"].pop("MOF_GUARDIANS_PAGE")
    c["mapper_code_banks"]["SMSBANK_ALGOL"] = 41
    c["include_dirs"] += ["out/diagnostics/official_v005", "out/diagnostics/algol_sms04"]
    extra = c["makesms_extra"]
    extra[extra.index("out/diagnostics/alis_combate_r8_v2/magic/magic.bin:0:19:41")] = (
        "out/diagnostics/official_v005/palma-magic.bin:0:18:42")
    extra[extra.index("out/diagnostics/fighters_select_r3/opening-grid.bin:0:79:109")] = (
        "out/diagnostics/official_v005/opening-algol.bin:0:128:109")
    assert extra.count("-mbank") == 8
    (P/".mddev/alis_v005_build.json").write_text(json.dumps(manifest, indent=2)+"\n")
    report = dict(cine=CINE, psg=info, fm=dict(source_sha256=FM, bytes=len(fm), loop=offset,
                   frames=1632), bank42=sha256((OUT/"palma.bin").read_bytes()).hexdigest())
    (OUT/"sources.json").write_text(json.dumps(report, indent=2)+"\n")
    print(report)


if __name__ == "__main__":
    main()
