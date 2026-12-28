"""Retrieve only public COMAP results; save snapshots for local indexing."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
import json
import re
import subprocess

import requests

HERE = Path(__file__).resolve().parent
CACHE = HERE / "tmp"
MATRIX = "https://contest.comap.com/undergraduate/contests/matrix/index.html"
PORTAL = "https://www.comap.org/?id=67&view=article"
RESULTS = "https://www.contest.comap.com/undergraduate/contests/mcm/contests/{year}/results/"

def public_get(url, dest, *, refresh=False, kind="html"):
    if dest.is_file() and not refresh:
        return dest.read_bytes()
    r = requests.get(url, timeout=(7, 45), headers={"User-Agent":"MCM-study-index/1.0"})
    r.raise_for_status()
    if kind == "pdf" and not r.content.lstrip().startswith(b"%PDF"):
        raise ValueError(f"{url} does not return PDF")
    dest.parent.mkdir(exist_ok=True, parents=True)
    dest.write_bytes(r.content)
    return r.content

def official_matrix(refresh=False):
    html = public_get(MATRIX, CACHE / 'matrix.html', refresh=refresh)
    urls = {}
    for link in re.findall(rb'''href=["']([^"']+/mcm/contests/\d{4}/results/[^"']+?\.pdf)''', html, re.I):
        url = urljoin(MATRIX, link.decode()).replace("http://", "https://")
        if urlsplit(url).hostname not in ("contest.comap.com","www.contest.comap.com"):
            continue
        urls[unquote(url.rsplit("/",1)[1])] = url
    return urls

def gather(years, refresh=False):
    urls = official_matrix(refresh)
    urls = {key:url for key,url in urls.items() if int(url.split('/results/')[0].split('/')[-1]) in years}
    if 2002 in years:
        for name in ("MCM2002Results.pdf","ICM2002Results.pdf"):
            urls[name] = RESULTS.format(year=2002)+name
    # The 2021 ICM index uses a space where the cross-year matrix has "_".
    for name,url in urls.items():
        if name.startswith("2021_ICM_"):
            urls[name] = url.replace("2021_ICM_Problem","2021_ICM%20Problem")
    (CACHE/'pdfs').mkdir(exist_ok=True)
    (CACHE/'sources.json').write_text(json.dumps(urls,indent=2), encoding='utf-8')
    def one(kv):
        name, url = kv
        try:
            data = public_get(url, CACHE/'pdfs'/name, refresh=refresh, kind="pdf")
            print(name,len(data),flush=True)
        except Exception as ex:
            print("SKIP",url,str(ex),flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(one, urls.items()))

def git_tree(repo, *, refresh=False):
    """Index paths and commit IDs only. No checkout, no PDF blobs."""
    if not re.fullmatch(r"[\w.-]+/[\w.-]+",repo):
        raise ValueError(repo)
    bare = CACHE / (repo.replace('/','_') + '.git')
    if not bare.exists():
        subprocess.run(["git","clone","--bare","--depth=1","--filter=blob:none","--single-branch",
                        f"https://github.com/{repo}.git",str(bare)],check=True,timeout=90)
    cmd = ["git","--git-dir="+str(bare)]
    if refresh:
        subprocess.run(cmd+["fetch","--depth=1","--filter=blob:none","origin","HEAD"],check=True,timeout=90)
    ref = "FETCH_HEAD" if refresh or (bare/"FETCH_HEAD").exists() else "HEAD"
    sha = subprocess.check_output(cmd+["rev-parse",ref],text=True).strip()
    tree = subprocess.check_output(cmd+["ls-tree","-r","--name-only","-z",sha]).decode().strip('\0').split('\0')
    return {"repo":repo, "commit":sha, "files":[f for f in tree if f.lower().endswith(".pdf")]}

if __name__ == '__main__':
    gather(range(2000,2027))

