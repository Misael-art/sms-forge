"""Verify bank identity, palette-safe title rise and the actual opponent's reaction."""
from pathlib import Path
from hashlib import sha256
from PIL import Image, ImageChops
import json
import sys

P = Path(__file__).resolve().parents[2]
D = P/"out/diagnostics"
base = Path(sys.argv[1])
v4 = (P/"changelog/roms/build_v004/rom.sms").read_bytes()
v5 = (base/"rom/master_of_fighters.sms").read_bytes()
digest = sha256(v5).hexdigest()
assert sha256(v4).hexdigest() == "1b9be5118daba515b77d31022162de9870ce2ae03ae1526fbbaea2688d8c4d31"
assert digest == json.loads((base/"build_record.json").read_text())["rom_sha256"]
assert len(v5) == len(v4) == 4194304


def banks(data, first, n=1):
    return data[first*16384:(first+n)*16384]


original = (P/"changelog/roms/build_v005/rom.sms").read_bytes()
assert sha256(original).hexdigest() == "4bb511297f59a10d213f77c7d8cb1158632f6c707bf0aee570981f0f924b1012"
if original == v5:
    for i,n in [(2,24),(27,12),(43,17),(61,1),(64,124)]:
        assert banks(v4,i,n) == banks(v5,i,n), (i,n)
    assert banks(v5,42) == (D/"official_v005/palma.bin").read_bytes()
else:
    changed = {i for i in range(256) if banks(v5,i) != banks(original,i)}
    print("Changed banks",sorted(changed))
    # Growth in the fixed code shifts the addresses referenced by other banks.
    # Only allow complete little-endian relocations by the exact linker delta.
    relocated = {39,40,41,62}
    assert changed <= {0,1,26,42,60,63,144,*relocated,*range(162,170)}
    for bank in relocated:
        old,new = banks(original,bank),banks(v5,bank)
        i=0
        while i<len(old):
            if old[i]==new[i]:
                i+=1
                continue
            before=int.from_bytes(old[i:i+2],"little")
            after=int.from_bytes(new[i:i+2],"little")
            if bank==40 and i in (0x3cb4,0x3ce1):  # _mof_dedicatoria_publish
                assert (before,after)==(0x535,0x574)
                i+=2
                continue
            assert before<after<0x8000 and after-before==0x4c, (bank,i,before,after)
            i+=2
    assert sum(x!=y for x,y in zip(banks(original,144),banks(v5,144))) == 8
    assert banks(v5,42) == (D/"official_v005_audio/palma.bin").read_bytes()
    for x,y in zip(banks(original,42),banks(v5,42)):
        if x!=y:
            assert x&0x90==0x90 and x&15!=15 and y==(x&0xf0)|max(0,(x&15)-2)
    assert banks(v5,162,8) == (D/"official_v005_audio/timeline.bin").read_bytes()
assert banks(v5,188,49) == (D/"algol_sms04/cine.bin").read_bytes()
print("Bound banks", digest)
if len(sys.argv)==2:
    sys.exit(0)

q = Path(sys.argv[2])
session = json.loads((q/"session.json").read_text())
assert session["rom_sha256"] == digest and session["closed"] == "closed"
assert session["cleanup"]["ok"]
states = session["states"]


def capture(name):
    data = json.loads((q/(name+".json")).read_text())
    assert data["session_id"] == session["session"] and data["rom_sha256"] == digest
    path = q/(name+".png")
    assert data["sha256"] == sha256(path.read_bytes()).hexdigest()
    image = Image.open(path).convert("RGB")
    assert image.size == (256,192)
    return image


def mask(image, y=112):
    area = image.crop((0,y,256,192))
    return ImageChops.difference(area, Image.new("RGB",area.size,area.getpixel((0,1)))).getbbox()


assert not mask(capture("logo"))
assert not mask(capture("pausa"))
assert states["pausa"]["frame"] == 62
ys = [mask(capture(key))[1] for key in ("subida","creditos","titulo")]
assert ys[0] > ys[1] > ys[2],ys
assert not states["titulo"]["missed"] and not states["titulo"]["spill"]
print("Prompt Y", [112+y for y in ys])
samples = json.loads((q/"campos.json").read_text())
assert len(samples)==930
assert all(row[1]==samples[0][1]+i and row[3]==samples[0][3] for i,row in enumerate(samples))
for field in (48,157,262,378,475,578,680,779):
    img = capture(f"cel{field:03d}")
    pilot = Image.open(P/f"out/qa/algol_sms04/f{field:03d}.png").convert("RGB")
    assert not ImageChops.difference(img,pilot).getbbox(),field
pilot = Image.open(P/'out/qa/algol_sms04_roster/alvo0.png').convert('RGB')
assert not ImageChops.difference(capture('cel856'),pilot).getbbox()
assert states["cel856"]["cel"]==9 and states["resultado"]["chapter"][4]==1
print("Cels 1-8 match approved pilot; KO and return confirmed")
