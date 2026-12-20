import hashlib
from io import BytesIO
from pathlib import Path
import tarfile
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
REPO = 'DigitalCyberSoft/eduke32-wasm'


def download(name, url, digest):
    path = ROOT / '.cache' / name
    path.parent.mkdir(exist_ok=True)
    if path.exists():
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(url, timeout=120) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Prüfsumme stimmt nicht: {name}')
    if not path.exists():
        path.write_bytes(data)
    return BytesIO(data)


def build():
    web = download('eduke32-wasm-web-v0.2.4.zip',
                   f'https://github.com/{REPO}/releases/download/v0.2.4/eduke32-wasm-web.zip',
                   '14c1f17c4582d30b8fb0e51904cfd82291ae02efa4e75c63d1eb05f8c3231912')
    src = download('source-v0.2.4.tar.gz',
                   f'https://codeload.github.com/{REPO}/tar.gz/refs/tags/v0.2.4',
                   '22495f51dd904538c9d40c3e2e09342de54859f7c9b17230c10e4c89fdf9544f')
    with zipfile.ZipFile(web) as archive:
        wasm = archive.read('eduke32-wasm-web/eduke32.wasm')
        js = archive.read('eduke32-wasm-web/eduke32.js').decode()
    # Replace Emscripten's shareware preloader with the launcher's MEMFS write.
    js = '// Modified 2026-12-20: removed .data preload\n' + js[:js.index('if(!Module["expectedDataFileDownloads"])')] + js[js.index('var programArgs='):]
    # v0.2.4 ReadSaveGameHeaders_Internal: avoid the crashing Xrealloc calls.
    # Omit allocator argument, keep array pointer, drop computed size instead
    # of calling realloc. Preserve instruction lengths and size locals.
    for addr in ('d4909a04', 'a4909a04'):
        pos = wasm.index(bytes.fromhex('41c0c1ac0428020041' + addr + '280200'), 0xfc180, 0xfd000)
        end = wasm.index(bytes.fromhex('10af02'), pos, pos+40)
        wasm = wasm[:pos] + b'\x01'*8 + wasm[pos+8:end] + b'\x1a\x01\x01' + wasm[end+3:]
    version = hashlib.sha256(js.encode() + wasm).hexdigest()[:16]
    page = (ROOT / 'index.html').read_text().replace('@VERSION@', version)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        out = Path(tmp)
        (out / 'engine.js').write_text(js)
        (out / 'engine.wasm').write_bytes(wasm)
        (out / 'index.html').write_text(page)
        with tarfile.open(fileobj=src) as upstream, tarfile.open(out / 'source.tar.gz', 'w:gz') as bundle:
            for item in upstream:
                if item.isfile() and '/assets/' not in item.name and '/sdk/samples/' not in item.name and not item.name.lower().endswith(('.grp', '.data', 'og-image.png')):
                    bundle.addfile(item, upstream.extractfile(item))
            for name in ('index.html', 'build.py'):
                bundle.add(ROOT / name, arcname=name)
        DIST.mkdir(exist_ok=True)
        for old in ('eduke32.data', 'eduke32.js', 'eduke32.wasm', 'eduke32-net.js', 'grp-manifest.json'):
            (DIST / old).unlink(missing_ok=True)
        for file in out.iterdir():
            file.replace(DIST / file.name)
    print('EDuke32 v0.2.4', version)


if __name__ == '__main__':
    build()
