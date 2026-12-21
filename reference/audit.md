# Word embedded figure audit

Run from the skill directory with Python 3.10+ (Pillow is optional for dimensions and DPI).

~~~sh
python -m pip install Pillow
python lib/check_docx.py manuscript.docx figures/
python tests/test_check_docx.py
~~~

Place only the expected TIFF files in the reference directory. The audit follows image references in the main Word document XML and compares original bytes using SHA-256. It prints image dimensions and DPI when available. The test builds a tiny XML fixture and checks that an unreferenced archive entry cannot satisfy the audit.

A successful exit indicates that every reference TIFF occurs in the body by hash. Unrelated images can be unmatched. Inspect missing files and errors on nonzero exit. A re-encoded image can have identical visual content and a different hash. Check the final PDF for placement, captions, cropping, duplicated figures and hidden alternatives. Headers, footers and external links are outside the audit. Use trusted local documents only.
