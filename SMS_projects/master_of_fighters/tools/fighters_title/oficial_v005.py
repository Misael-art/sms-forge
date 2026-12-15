"""Repack the approved Algol stream, Palma score and title map from local sources."""
from pathlib import Path
from hashlib import sha256
import json
import struct
import sys

P = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(P / "tools"))
from pack_alis_matchup import recording_frames, score
sys.path.insert(0, str(P.parents[1]/"tools/sms_wrapper"))
from pack import carray, tileset
from trilhas_v005 import arrange
import re

D = P / "out/diagnostics"
OUT = D / "official_v005_audio"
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


def title_mix(tracks):
    # The first 155 bytes and the loop marker belong to the approved J.J. cut.
    # Only adjust uncompressed PSG volume latches in the 16-bar menu theme.
    header = (D/"fighters_select_r3/fighters_ui.h").read_text()
    prefix, body = header.split("{",1)
    notes, rest = body.split("};",1)
    raw = bytes(int(x) for x in notes.strip().strip(",").split(","))
    assert raw[155] == 1 and "#define UI_LOOP 156u" in rest
    assert raw[-1] == 0 and min(raw[156:-1]) >= 0x38
    mix = bytearray(raw)
    for index in range(156,len(raw)-1):
        value = raw[index]
        if value & 0x90 == 0x90 and value & 15 != 15:
            mix[index] = (value & 0xf0) | max(0, (value & 15)-2)
    assert mix[:156] == raw[:156]
    lines = [",".join(map(str,mix[i:i+24]))+"," for i in range(0,len(raw),24)]
    end = re.search(r"#define NATIVE_TOTAL (\d+)u", (D/"fighters_select_r3/mundos_native_data.h").read_text())[1]
    rest += f"\n#define INTRO_COMPLETE {end}u\n"
    rest += carray("pick_theme",tracks["selection"])+carray("pick_fanfare",tracks["chosen"])
    (OUT/"fighters_ui.h").write_text(prefix+"{\n"+"\n".join(lines)+"\n};"+rest)


def main():
    OUT.mkdir(exist_ok=True)
    timeline,tracks = arrange(D/"fighters_journey", OUT, carray)
    title_mix(tracks)
    cine = (D/"algol_sms04/cine.bin").read_bytes()
    assert len(cine) == 49*BANK and sha256(cine).hexdigest() == CINE
    magic = (D/"alis_combate_r8_v2/magic/magic.bin").read_bytes()
    assert len(magic) == 19*BANK
    fm, offset = title_fm()
    psg, _, info = score(ARCHIVES, "PSG", "Title", PSG, startup_phase=True)
    assert len(fm)+len(psg) <= BANK and info["frames"] == 1632
    # Lift faint PSG sustains in Palma. The source FM registers, pitch,
    # timing, loop marker and all explicit rests are kept byte for byte.
    assert min(v for v in psg if v>1)>=0x38
    info['native_sha256']=sha256(psg).hexdigest()
    info['volume_steps']=2
    for index,value in enumerate(psg):
        if value & 0x90 == 0x90 and value & 15 != 15:
            psg[index] = (value & 0xf0) | max(0, (value & 15)-2)
    info['mixed_sha256']=sha256(psg).hexdigest()
    music = fm + psg
    (OUT/"palma.bin").write_bytes(music.ljust(BANK,b"\xff"))
    # makesms accepts eight merge ranges. Concatenate adjacent banks before
    # invoking it, otherwise the ninth range can be skipped with exit code 0.
    (OUT/"palma-magic.bin").write_bytes(music.ljust(BANK,b"\xff")+magic[2*BANK:])
    grid = (D/"fighters_select_r3/opening-grid.bin").read_bytes()
    assert len(grid)==79*BANK
    page = tileset(0)[0]
    before = grid[35*BANK:36*BANK]
    changes = [i for i,(a,b) in enumerate(zip(before,page)) if a!=b]
    assert changes and len(changes)<=32 and (changes[0]-18)//32==(changes[-1]-18)//32
    assert grid[53*BANK:61*BANK]==(D/"fighters_journey/timeline.bin").read_bytes()
    grid = grid[:35*BANK]+page+grid[36*BANK:53*BANK]+timeline+grid[61*BANK:]
    (OUT/"opening-algol.bin").write_bytes(grid+cine)
    (OUT/"palma.h").write_text(f"#define MOF_ALGOL_DATA 188u\n#define PALMA_BANK 42u\n#define PALMA_LOOP {32768+offset}u\n"
                               f"#define PALMA_PSG {32768+len(fm)}u\n")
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
    c["include_dirs"].insert(0,"out/diagnostics/official_v005_audio")
    c["include_dirs"].append("out/diagnostics/algol_sms04")
    extra = c["makesms_extra"]
    extra[extra.index("out/diagnostics/alis_combate_r8_v2/magic/magic.bin:0:19:41")] = (
        "out/diagnostics/official_v005_audio/palma-magic.bin:0:18:42")
    extra[extra.index("out/diagnostics/fighters_select_r3/opening-grid.bin:0:79:109")] = (
        "out/diagnostics/official_v005_audio/opening-algol.bin:0:128:109")
    assert extra.count("-mbank") == 8
    (P/".mddev/alis_v005_build.json").write_text(json.dumps(manifest, indent=2)+"\n")
    report = dict(cine=CINE, psg=info, fm=dict(source_sha256=FM, bytes=len(fm), loop=offset,
                   frames=1632), bank42=sha256((OUT/"palma.bin").read_bytes()).hexdigest())
    report["cues"]={name:dict(bytes=len(blob),sha256=sha256(blob).hexdigest()) for name,blob in tracks.items()}
    report["title_changed_bytes"]=changes
    (OUT/"sources.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)


if __name__ == "__main__":
    main()
