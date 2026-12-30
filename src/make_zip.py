# usage : python make_zip.py   -> ../xre_controller_smoothing-v1.0.zip
import zipfile, os
here = os.path.dirname(os.path.abspath(__file__)); mod = os.path.join(here, '..', 'module')
out = os.path.join(here, '..', 'xre_controller_smoothing-v1.0.zip')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for d, _, fs in sorted(os.walk(mod)):
        for f in sorted(fs):
            p = os.path.join(d, f); n = os.path.relpath(p, mod).replace(os.sep, '/')
            i = zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED
            i.create_system = 3
            i.external_attr = (0o100755 if n.endswith('.sh') or n.endswith('update-binary') else 0o100644) << 16
            z.writestr(i, open(p, 'rb').read())
print(os.path.normpath(out))
