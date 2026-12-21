"""Read-only audit of body-referenced Word images against a TIFF directory."""
import argparse, hashlib, posixpath, zipfile
from pathlib import Path
from urllib.parse import unquote
import xml.etree.ElementTree as ET
try:
    from PIL import Image
except ImportError:
    Image = None
from io import BytesIO

def digest(data):
    return hashlib.sha256(data).hexdigest()

def audit(doc, folder):
    files = sorted(f for f in folder.iterdir() if f.suffix.lower() in ('.tif','.tiff') and f.is_file())
    if not files:
        raise SystemExit('No reference TIFFs')
    refs = {f: digest(f.read_bytes()) for f in files}
    seen = set()
    with zipfile.ZipFile(doc) as z:
        rels = {r.get('Id'): r for r in ET.fromstring(z.read('word/_rels/document.xml.rels'))}
        root = ET.fromstring(z.read('word/document.xml'))
        for el in root.iter():
            if el.tag.split('}')[-1] not in ('blip','imagedata'):
                continue
            for attr, rid in el.attrib.items():
                if attr.split('}')[-1] not in ('embed','id','link'):
                    continue
                rel = rels.get(rid)
                if rel is None or rel.get('TargetMode') == 'External':
                    print(rid,'external or unresolved')
                    continue
                path = posixpath.normpath(posixpath.join('word',unquote(rel.get('Target')))).lstrip('/')
                data = z.read(path)
                h = digest(data)
                seen.add(h)
                names = [f.name for f in refs if refs[f] == h]
                try:
                    if Image is None:
                        raise OSError
                    with Image.open(BytesIO(data)) as im:
                        info = (im.size, im.info.get('dpi'))
                except (OSError, ValueError):
                    info = 'metadata unavailable'
                print(rid,path,info,h, names or 'unmatched')
    missing = [f.name for f in refs if refs[f] not in seen]
    print('Reference TIFFs absent by SHA-256:', missing)
    return int(bool(missing))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('docx',type=Path)
    ap.add_argument('tif_dir',type=Path)
    args = ap.parse_args()
    raise SystemExit(audit(args.docx,args.tif_dir))
