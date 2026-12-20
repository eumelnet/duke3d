import hashlib
from pathlib import Path
import struct
import sys
import tempfile

SHA = '7c729a8f1f2877869feab30b77a062812cd927b8209452892c1b51d69247babc'
SIZE = 26524524


def load(directory):
    path = Path(directory) / 'DUKE3D.GRP'
    if path.is_symlink() or not path.is_file() or path.stat().st_size != SIZE:
        raise ValueError('DUKE3D.GRP der Vollversion 1.3D erwartet')
    data = path.read_bytes()
    if struct.unpack_from('<12sI', data) != (b'KenSilverman', 339):
        raise ValueError('Ungültiger GRP-Kopf')
    entries = {name.rstrip(b'\0'): size for name, size in
               struct.iter_unpack('<12sI', data[16:16*340])}
    required = (b'GAME.CON', b'DEFS.CON', b'USER.CON', b'E1L1.MAP', b'E2L1.MAP', b'E3L1.MAP')
    if not all(entries.get(n) for n in required) or hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError('Unvollständige oder abweichende Version')
    return data


if __name__ == '__main__':
    data = load(sys.argv[1])
    dest = Path(__file__).resolve().parent / 'data'
    dest.mkdir(exist_ok=True)
    target = dest / 'DUKE3D.GRP'
    if dest.is_symlink() or target.is_symlink() or (target.exists() and target.read_bytes() != data):
        sys.exit('Abweichendes Ziel – Import abgebrochen')
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        staged = Path(tmp) / target.name
        staged.write_bytes(data)
        load(tmp)
        staged.replace(target)
    print(target, SHA)
