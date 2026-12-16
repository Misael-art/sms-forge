"""Bind the three slot-2 audio banks and the visual pack to a separate study."""
from trilha import OUT, PROJECT, BANK
import json
config=json.loads((PROJECT/'.mddev/project.json').read_text())
config['region_target']=['NTSC']
extra=['-pp']
for asset,start in [('ritual_audio',2),('ritual_visual',5)]:
    path=OUT/(asset+'.bin')
    blocks,tail=divmod(path.stat().st_size,BANK)
    assert not tail and blocks and (start!=2 or blocks==3)
    extra+=['-mbank',f'{path.relative_to(PROJECT)}:0:{blocks}:{start}']
config['toolchain'].update(defines={'MOF_RITUAL_PILOT':1},
    include_dirs=[str(OUT.relative_to(PROJECT)), 'tools/ritual_piloto'],makesms_extra=extra)
(OUT/'build.json').write_text(json.dumps(config,indent=2)+'\n')
