import json,base64,pathlib,numpy as np
AQUI=pathlib.Path(__file__).resolve().parent; SITE=AQUI.parent.parent/'site'
d=json.load(open(SITE/'malha.json'))
def dec(p):
    pos=np.frombuffer(base64.b64decode(p['pos']),dtype=np.float32).reshape(-1,3)
    idx=np.frombuffer(base64.b64decode(p['idx']),dtype=np.uint16 if p.get('idxType')=='uint16' else np.uint32).reshape(-1,3)
    return pos,idx
