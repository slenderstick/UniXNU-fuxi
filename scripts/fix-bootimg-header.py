#!/usr/bin/env python3
"""Make a UniXNU boot.img acceptable to the Xiaomi 13 (fuxi) ABL used with PixelOS / Android 17 firmware.

unixnu bootimg emits an Android boot image v4 with os_version = 0 and a 4096-byte all-zero boot signature
(signature_size = 4096). That ABL answers `fastboot boot` with `usb_read failed (e00002ed)` and resets, while the
stock PixelOS boot image (os_version 0x220001ab, signature_size 0) boots. This drops the empty signature block and
sets both header fields to the stock values. Verified on an 8 GB / 256 GB fuxi (Booting OKAY, UEFI + XNU start).

usage: scripts/fix-bootimg-header.py IN [OUT]   (OUT defaults to IN, rewritten in place)
"""
import struct
import sys
from pathlib import Path

OS_VERSION = 0x220001AB      # stock fuxi PixelOS boot_b header word
SIG_BLOCK = 4096


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2]) if len(sys.argv) == 3 else src
    blob = bytearray(src.read_bytes())
    if blob[:8] != b'ANDROID!' or struct.unpack_from('<I', blob, 40)[0] != 4:
        sys.exit(f'{src}: not an Android boot image v4')
    sig_size = struct.unpack_from('<I', blob, 1580)[0]
    if sig_size:
        if sig_size != SIG_BLOCK or any(blob[-SIG_BLOCK:]):
            sys.exit(f'{src}: unexpected boot signature ({sig_size} bytes, non-zero); refusing to strip it')
        del blob[-SIG_BLOCK:]
    struct.pack_into('<I', blob, 16, OS_VERSION)
    struct.pack_into('<I', blob, 1580, 0)
    dst.write_bytes(blob)
    print(f'{dst}: {len(blob)} bytes, os_version={OS_VERSION:#x}, signature_size=0')


if __name__ == '__main__':
    main()
