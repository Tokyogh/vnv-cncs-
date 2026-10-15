from pathlib import Path
b = Path('docs/vinova-redesign/R00-baseline.md').read_bytes()
if b.startswith(b'\xef\xbb\xbf'):
    b = b[3:]
Path('docs/vinova-redesign/R00-baseline.md').write_bytes(b)
