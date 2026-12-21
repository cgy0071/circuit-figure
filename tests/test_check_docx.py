from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from check_docx import audit

class BodyReferences(unittest.TestCase):
    def test_unused_image(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            refs = root / 'refs'
            refs.mkdir()
            source = refs / 'diagram.tif'
            source.write_bytes(b'fixture for byte comparison')
            doc = root / 'sample.docx'
            with ZipFile(doc, 'w') as z:
                z.writestr('word/document.xml', '<doc xmlns:a="urn:a" xmlns:r="urn:r"><a:blip r:embed="rId9"/></doc>')
                z.writestr('word/_rels/document.xml.rels', '<Relationships><Relationship Id="rId9" Target="media/current.tiff"/></Relationships>')
                z.writestr('word/media/current.tiff', source.read_bytes())
                z.writestr('word/media/unused.tiff', b'unused')
            self.assertEqual(audit(doc, refs), 0)
            (refs / 'unused.tiff').write_bytes(b'unused')
            self.assertEqual(audit(doc, refs), 1)


if __name__ == "__main__":
    unittest.main()
