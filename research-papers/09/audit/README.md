# Proof-gap audit verification package

The original larger archive is distributed in three byte-exact parts because of the upload transport limit. Download all three parts into the same directory:

- [LockLab-09-Proof-Gap-Audit.zip.part-00](LockLab-09-Proof-Gap-Audit.zip.part-00)
- [LockLab-09-Proof-Gap-Audit.zip.part-01](LockLab-09-Proof-Gap-Audit.zip.part-01)
- [LockLab-09-Proof-Gap-Audit.zip.part-02](LockLab-09-Proof-Gap-Audit.zip.part-02)

Reassemble from this directory:

```sh
cat LockLab-09-Proof-Gap-Audit.zip.part-* > LockLab-09-Proof-Gap-Audit.zip
echo "a58a9a68e64e0e02a3cc7cc44ca8714202fc8bf290727bbc00279bd9eb042e2d  LockLab-09-Proof-Gap-Audit.zip" | sha256sum -c -
unzip -t LockLab-09-Proof-Gap-Audit.zip
```

The reconstructed archive is identical to the original. The 29 numbered study packages are separate, complete ZIP files.
