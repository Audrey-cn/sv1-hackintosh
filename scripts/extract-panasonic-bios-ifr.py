#!/usr/bin/env python3
"""
Extract AMI Aptio V Setup IFR text from official Panasonic Let's Note / TOUGHBOOK
BIOS update executables (e.g., BIOS_SV1_V200L24.exe).

Pipeline:
  1. Carve embedded Microsoft CAB (MSCF) from the outer SFX .exe
  2. Extract inner BiosUpdate_*.exe via bsdtar
  3. Extract largest PE .rsrc payload (Panasonic MS-XCA LZNT1 compressed ROM)
  4. Decompress LZNT1 -> raw UEFI BIOS ROM
  5. Locate UEFI LZMA FVMAIN section and decompress up to AMI Setup FFS
     (GUID 899407D7-99FE-43D8-9A21-79EC328CAC21)
  6. Run IFRExtractor-RS to produce human-readable Setup IFR text

Usage:
  python3 scripts/extract-panasonic-bios-ifr.py <BIOS_xxx.exe> <out_dir> [--ifrextractor /path/to/ifrextractor]
"""
import argparse
import lzma
import struct
import subprocess
import sys
from pathlib import Path

SETUP_GUID_LE = bytes.fromhex("d7079489fe99d8439a2179ec328cac21")
LZMA_GUID_LE = bytes.fromhex("98584eee143959429d6edc7bd79403cf")


def decompress_lznt1(buf: bytes) -> bytes:
    out = bytearray()
    pos = 0
    n = len(buf)
    while pos + 2 <= n:
        hdr = struct.unpack_from("<H", buf, pos)[0]
        pos += 2
        if hdr == 0:
            break
        chunk_size = (hdr & 0x0FFF) + 1
        is_compressed = bool(hdr & 0x8000)
        end = min(pos + chunk_size, n)
        if not is_compressed:
            out.extend(buf[pos:end])
            pos = end
            continue
        chunk_start = len(out)
        while pos < end:
            flags = buf[pos]
            pos += 1
            for bit in range(8):
                if pos >= end:
                    break
                if not (flags & (1 << bit)):
                    out.append(buf[pos])
                    pos += 1
                else:
                    if pos + 2 > end:
                        break
                    token = struct.unpack_from("<H", buf, pos)[0]
                    pos += 2
                    written = len(out) - chunk_start
                    shift = 12
                    x = written - 1
                    while x >= 0x10:
                        x >>= 1
                        shift -= 1
                    length = (token & ((1 << shift) - 1)) + 3
                    disp = (token >> shift) + 1
                    for _ in range(length):
                        out.append(out[-disp])
        pos = end
    return bytes(out)


def extract_largest_rsrc(pe_bytes: bytes) -> bytes:
    pe_off = struct.unpack_from("<I", pe_bytes, 0x3C)[0]
    num_sec = struct.unpack_from("<H", pe_bytes, pe_off + 6)[0]
    opt_sz = struct.unpack_from("<H", pe_bytes, pe_off + 20)[0]
    sec_off = pe_off + 24 + opt_sz
    rsrc_rva = rsrc_raw = 0
    for i in range(num_sec):
        o = sec_off + i * 40
        name = pe_bytes[o : o + 8].rstrip(b"\x00").decode("latin1")
        _, vaddr, _, roff = struct.unpack_from("<IIII", pe_bytes, o + 8)
        if name == ".rsrc":
            rsrc_rva, rsrc_raw = vaddr, roff
            break
    if not rsrc_raw:
        raise RuntimeError("No .rsrc section found in inner BIOS updater PE")

    best = b""

    def walk(off: int) -> None:
        nonlocal best
        n_named, n_id = struct.unpack_from("<HH", pe_bytes, rsrc_raw + off + 12)
        for i in range(n_named + n_id):
            _, data_off = struct.unpack_from("<II", pe_bytes, rsrc_raw + off + 16 + i * 8)
            if data_off & 0x80000000:
                walk(data_off & 0x7FFFFFFF)
            else:
                rva, sz, _, _ = struct.unpack_from("<IIII", pe_bytes, rsrc_raw + data_off)
                if sz > len(best):
                    raw = rsrc_raw + (rva - rsrc_rva)
                    best = pe_bytes[raw : raw + sz]

    walk(0)
    return best


def main() -> int:
    ap = argparse.ArgumentParser(description="Extract AMI Setup IFR from Panasonic BIOS .exe")
    ap.add_argument("bios_exe", type=Path, help="Path to official Panasonic BIOS_xxx.exe")
    ap.add_argument("out_dir", type=Path, help="Output directory")
    ap.add_argument("--ifrextractor", type=Path, default=Path("build/tools/ifrextractor"))
    args = ap.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    outer = args.bios_exe.read_bytes()
    cab_off = outer.find(b"MSCF\x00\x00\x00\x00")
    if cab_off == -1:
        raise RuntimeError("No embedded Microsoft CAB (MSCF) found")
    cab_path = args.out_dir / "payload.cab"
    cab_path.write_bytes(outer[cab_off:])

    extracted = args.out_dir / "cab_extracted"
    extracted.mkdir(exist_ok=True)
    subprocess.run(["tar", "-xf", str(cab_path), "-C", str(extracted)], check=True)
    inner_exes = sorted(extracted.glob("*.exe"), key=lambda p: p.stat().st_size, reverse=True)
    if not inner_exes:
        raise RuntimeError("No inner .exe extracted from CAB")

    rsrc = extract_largest_rsrc(inner_exes[0].read_bytes())
    expected_sz = struct.unpack_from("<I", rsrc, 4)[0]
    rom = decompress_lznt1(rsrc[8:])
    rom_path = args.out_dir / "bios_decompressed.rom"
    rom_path.write_bytes(rom)
    print(f"[1/3] Decompressed LZNT1 ROM: {len(rom)} bytes (header expected {expected_sz})")

    # Find UEFI LZMA guided section containing Setup FFS
    pos = 0
    setup_ffs = None
    while True:
        idx = rom.find(LZMA_GUID_LE, pos)
        if idx == -1:
            break
        # Guided section header: 16B GUID + 2B DataOffset + 2B Attributes (preceded by 4B section header)
        data_offset = struct.unpack_from("<H", rom, idx + 16)[0]
        stream_start = (idx - 4) + data_offset
        if stream_start < len(rom) and rom[stream_start : stream_start + 1] == b"\x5d":
            dec = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE)
            out = bytearray()
            for chunk_off in range(stream_start, min(len(rom), stream_start + 8 * 1024 * 1024), 4096):
                try:
                    out.extend(dec.decompress(rom[chunk_off : chunk_off + 4096]))
                except Exception:
                    break
            s_off = out.find(SETUP_GUID_LE)
            if s_off != -1:
                ffs_sz = out[s_off + 20] | (out[s_off + 21] << 8) | (out[s_off + 22] << 16)
                setup_ffs = bytes(out[s_off : s_off + ffs_sz])
                print(f"[2/3] Extracted Setup FFS: {len(setup_ffs)} bytes (from LZMA @ 0x{stream_start:x})")
                break
        pos = idx + 16

    if not setup_ffs:
        raise RuntimeError("Could not locate AMI Setup FFS (899407D7-99FE-43D8-9A21-79EC328CAC21)")

    ffs_path = args.out_dir / "setup_ffs.bin"
    ffs_path.write_bytes(setup_ffs)

    if args.ifrextractor.exists():
        subprocess.run([str(args.ifrextractor), str(ffs_path)], check=True)
        print(f"[3/3] IFR extraction complete in {args.out_dir}")
    else:
        print(f"[3/3] Saved {ffs_path}; run IFRExtractor-RS on it to produce human-readable IFR text.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
