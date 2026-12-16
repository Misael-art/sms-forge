"""Side-by-side Emulicious captures. Use the common input interval, one column per ROM."""
from pathlib import Path
import hashlib
import json
import struct
import subprocess
import sys

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def compare(old,new):
    script=(old/'front.inputs').read_bytes()
    assert script==(new/'front.inputs').read_bytes()
    count=len(script)//2
    info=[]
    for folder in (old,new):
        session=json.loads((folder/'session.json').read_bytes())
        movie=session['movie']
        assert session['state']=='closed' and movie['count']>=count
        assert digest(Path(movie['source']))==movie['rgb_sha256']
        logs=list(struct.iter_unpack('>Q136s',(folder/'fight.commits').read_bytes()))
        assert len(logs)==count
        hz=(count-1)*1e9/(logs[-1][0]-logs[0][0])
        assert 58<hz<61
        poses=[]
        positions=[]
        x,y=111,144
        for i,(_,b) in enumerate(logs):
            if b[:4]==b'MFD1' and not b[4]&1:
                x,y=b[18],b[20]
                if not poses or b[14]!=poses[-1][1]:
                    poses.append([i,b[14]])
            positions.append((min(160,max(0,x-48)),min(120,max(0,y-62))))
        info.append(dict(rom=session['rom_sha256'],source=movie['source'],hz=hz,
                         poses=poses,positions=positions))
    assert info[0]['rom']!=info[1]['rom']
    target=new/'Alis-comparativo.mp4'
    # 3x full framebuffer and 8x tracked crop. All labels are outside both views.
    graph=[]
    for j,(text,color) in enumerate([('ANTES','ffba82'),('AGORA','72efdc')]):
        graph.append(f'[{j}:v]split=2[f{j}][c{j}]')
        graph.append(f'[f{j}]scale=768:576:flags=neighbor[full{j}]')
        pos=info[j].pop('positions')
        commands=new/f'camera-{j}.txt'
        commands.write_text(''.join(f'{max(0,i-.25)/info[1]["hz"]:.8f} crop@p{j} x {x}, crop@p{j} y {y};\n'
                                   for i,(x,y) in enumerate(pos) if not i or pos[i-1]!=(x,y)))
        graph.append(f'[c{j}]sendcmd=f={commands},crop@p{j}=96:72:63:82,scale=768:576:flags=neighbor[detail{j}]')
        graph.append(f'[full{j}][detail{j}]vstack,pad=780:1216:6:58:color=0x101629,'
                     f'drawtext=fontfile=/usr/share/fonts/TTF/DejaVuSans-Bold.ttf:text={text}:fontcolor=0x{color}:fontsize=26:x=24:y=14,'
                     f'drawtext=text=ALIS  /  PALMA:fontcolor=white:fontsize=20:x=w-tw-24:y=17[col{j}]')
    graph.append('[col0][col1]hstack,format=yuv420p[v]')
    args=['ffmpeg','-v','error','-nostdin','-n','-filter_complex_threads','1']
    for item in info:
        args+=['-threads','1','-f','rawvideo','-pix_fmt','rgb24','-s','256x192',
               '-framerate',str(info[1]['hz']),'-i',item['source']]
    subprocess.run(args+['-i',str(new/'Pulso-de-Dois-Mundos.wav'),'-filter_complex',';'.join(graph),
                         '-map','[v]','-map','2:a','-t',str(count/info[1]['hz']),'-c:v','libx264','-threads','1',
                         '-preset','veryfast','-crf','13','-c:a','aac','-b:a','192k','-movflags','+faststart',str(target)],check=True)
    (new/'comparativo.json').write_text(json.dumps(dict(inputs=digest(old/'front.inputs'),frames=count,
        captures=info,sha256=digest(target)),indent=2))


if __name__=='__main__':
    compare(*map(Path,sys.argv[1:]))
