"""
Firma manual de .pkpass con openssl (alternativa al backend).
Uso:
  python scripts/sign_pkpass.py pass.json certs/pass_cert.pem certs/pass_key.pem certs/wwdr.pem salida.pkpass
Requiere certificados de Apple Developer (ver SETUP_APPLE_GOOGLE.md).
"""
import sys, json, hashlib, zipfile, io, os
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

def main():
    if len(sys.argv)!=6:
        print(__doc__); sys.exit(1)
    pass_path, cert_path, key_path, wwdr_path, out = sys.argv[1:6]
    pass_json = open(pass_path,'rb').read()
    manifest = {"pass.json": hashlib.sha1(pass_json).hexdigest()}
    manifest_json = json.dumps(manifest, separators=(',',':')).encode()
    priv = serialization.load_pem_private_key(open(key_path,'rb').read(), password=None)
    sig = priv.sign(manifest_json, padding.PKCS1v15(), hashes.SHA1())
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('pass.json', pass_json)
        z.writestr('manifest.json', manifest_json)
        z.writestr('signature', sig)
        z.writestr('icon.png', bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000a49444154789c6360000000020001e221bc330000000049454e44ae426082'))
    print(f"✅ {out} generado")

if __name__=='__main__':
    main()
