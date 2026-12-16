"""Gerar duas tomadas com Piper Faber em ONNX Runtime 1.32.0 CPU."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
import onnxruntime as ort
from scipy.io.wavfile import write

from trilha import OUT, CALL, CRY


def main(folder):
    # rhasspy/piper-voices pt/pt_BR/faber/medium. Nenhum download implícito.
    model, config = folder/'faber.onnx', folder/'faber.onnx.json'
    assert sha256(model.read_bytes()).hexdigest() == '75e913eb463db0b6ac7ddf68d3e4c9ac19ace36dc3b710a81039b448352b8ffc'
    assert sha256(config.read_bytes()).hexdigest() == '6b6801319e5a70aa4d75c63343515f55d1cd671ecd1ac511586bc16216812261'
    chars = json.loads(config.read_text())['phoneme_id_map']
    opt = ort.SessionOptions()
    opt.intra_op_num_threads = opt.inter_op_num_threads = 1
    opt.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    ort.set_seed(148)
    synth = ort.InferenceSession(str(model), sess_options=opt, providers=['CPUExecutionProvider'])
    OUT.mkdir(exist_ok=True,parents=True)
    phrases = ['sˈɔw nˈeɡɾo!', 'sˈɔw! nˈeɡɾo!', 'sˈɔw nˈeɡɾʊ!', 'sˈɔw nˈeɡɾu.',
               'despˈɛɾta!', 'dɛspˈɛːɾta!', 'dˈes pˈɛɾta!']
    # Repetir a ordem das leituras para reproduzir a semente.
    for n,phrase in enumerate(phrases):
        ids = [1]
        for ch in phrase:
            ids.extend(chars[ch]+[0])
        ids.append(2)
        args = {'input':np.array([ids],np.int64),
                'input_lengths':np.array([len(ids)],np.int64),
                'scales':np.array([.63,1.16,.4],np.float32)}
        a = synth.run(None,args)[0].flatten()
        if n in (0,6):
            start = CALL if n == 0 else CRY
            write(OUT/f'tomada-{start}.wav',22050,(a/np.max(abs(a))*29000).astype('int16'))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
