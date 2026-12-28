"""Optional embedding model. Download only public ONNX weights and tokenizer, pin checksums."""
import hashlib
from pathlib import Path
import requests
BASE='https://huggingface.co/Xenova/multilingual-e5-small/resolve/761b726dd34fb83930e26aab4e9ac3899aa1fa78/'
CHECKS={'tokenizer.json':'0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39',
        'onnx/model_int8.onnx':'4d24e2bc01a447951524466ef533e52944bf48509e6552810bcee1a2711cb02c'}
def main():
    folder=Path(__file__).resolve().parents[1]/'app/e5'
    folder.mkdir(exist_ok=True)
    for location,sha in CHECKS.items():
        p=folder/Path(location).name
        if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==sha:continue
        temp=p.with_suffix('.part')
        with requests.get(BASE+location,stream=True,timeout=(15,180)) as r:
            if r.status_code!=200:raise ValueError('download returned HTTP '+str(r.status_code))
            with temp.open('wb') as f:
                for block in r.iter_content(1024*512):f.write(block)
        if hashlib.sha256(temp.read_bytes()).hexdigest()!=sha:raise ValueError('model checksum failed')
        temp.replace(p)
        print(p.name,p.stat().st_size,flush=True)
if __name__=='__main__':main()
