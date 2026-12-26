from pathlib import Path
TR = ['models','acquisitions','optimizer','evaluation','space']
DV = ['context','archive']
TE = ['heteroscedastic','deep_gp']

def load(root, keys):
    rows=[]
    for item in keys:
        raw = (Path(root)/(item+'.py')).read_bytes().rstrip()+b'\n'
        rows.extend(s.decode('latin1') for s in raw.split(b'\n') if s)
    return rows
