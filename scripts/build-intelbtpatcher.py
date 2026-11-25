#!/usr/bin/env python3
"""Build and verify IntelBTPatcher 2.5.0 RELEASE with the local kernel SDKs.

Run from any directory: python3 /path/to/sv1-hackintosh/scripts/build-intelbtpatcher.py
Requires Apple's command line tools and the sources/SDKs already under build/.
"""

import argparse
import plistlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NAME = "IntelBTPatcher"
IDENTIFIER = "com.zxystd.IntelBTPatcher"
VERSION = "2.5.0"


def run(command):
    """Run an argv list without a shell; retain stderr and fail on errors."""
    return subprocess.run(
        [str(arg) for arg in command],
        cwd=ROOT,
        check=True,
        text=True,
        stdout=subprocess.PIPE,
    ).stdout


def render_info_plist(source):
    """Expand Xcode's variables without rewriting the upstream plist."""
    variables = {
        "DEVELOPMENT_LANGUAGE": "en",
        "EXECUTABLE_NAME": NAME,
        "PRODUCT_BUNDLE_IDENTIFIER": IDENTIFIER,
        "PRODUCT_NAME": NAME,
        "PRODUCT_NAME:rfc1034identifier": NAME,
        "PRODUCT_BUNDLE_PACKAGE_TYPE": "KEXT",
        "MARKETING_VERSION": VERSION,
        "CURRENT_PROJECT_VERSION": VERSION,
    }
    data = source.read_bytes()
    for key, value in variables.items():
        data = data.replace(("$(" + key + ")").encode(), value.encode())
    if b"$(" in data or b"${" in data:
        raise ValueError("Unexpanded Xcode variable in source Info.plist")
    info = plistlib.loads(data)
    for key in ("CFBundleVersion", "CFBundleShortVersionString"):
        if info[key] != VERSION:
            raise ValueError(f"{key} must be {VERSION}")
    return data


def verify(bundle):
    """Reject the wrong Mach-O type, missing lifecycle, or userspace ABI."""
    executable = bundle / "Contents/MacOS" / NAME
    description = run(["file", "-b", executable]).strip()
    print(description, flush=True)
    if description != "Mach-O 64-bit kext bundle x86_64":
        raise ValueError(f"Unexpected executable type: {description}")
    print(run(["plutil", "-lint", bundle / "Contents/Info.plist"]), end="")

    defined = set(run(["xcrun", "nm", "-Uj", executable]).split())
    required = {
        "_kmod_info", "__start", "__stop", "__realmain", "__antimain",
        f"_{NAME}_kern_start", f"_{NAME}_kern_stop",
    }
    missing = required - defined
    if missing:
        raise ValueError("Missing defined lifecycle symbols: " + ", ".join(sorted(missing)))

    undefined = run(["xcrun", "nm", "-u", executable]).split()
    forbidden = (
        "chkstk_darwin", "___stack_chk", "___memcpy_chk", "___memmove_chk",
        "___memset_chk", "___strcpy_chk", "___strcat_chk", "___snprintf_chk",
        "DispatchE5IORPC", "__ZNSt3__1", "___cxa_throw", "___gxx_personality",
        "__Unwind_", "_pthread_", "_dispatch_", "__ZN15CIntelBTPatcher",
    )
    userspace = {"_malloc", "_calloc", "_realloc", "_free", "_printf", "_fprintf",
                 "_fopen", "_fclose", "_puts", "_abort", "_exit", "_dlopen", "_dlsym"}
    bad = sorted(symbol for symbol in undefined
                 if symbol in userspace or any(part in symbol for part in forbidden))
    if bad:
        raise ValueError("Unexpected undefined symbols: " + ", ".join(bad))
    print("Defined lifecycle symbols: " + ", ".join(sorted(required)))
    print(f"nm -u: {len(undefined)} kernel/Lilu imports; no forbidden imports", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "build/IntelBluetoothFirmware-src",
                        help="IntelBluetoothFirmware source tree")
    parser.add_argument("--sdk", type=Path, default=ROOT / "build/sdk/MacKernelSDK",
                        help="MacKernelSDK directory")
    parser.add_argument("--lilu", type=Path, default=ROOT / "build/sdk/Lilu-DEBUG/Lilu.kext",
                        help="Lilu SDK kext containing Headers/ and Library/")
    parser.add_argument("--output", type=Path, default=ROOT / "build/kexts-stage",
                        help="directory receiving IntelBTPatcher.kext")
    args = parser.parse_args()
    source = args.source.resolve() / NAME
    sdk = args.sdk.resolve()
    lilu = args.lilu.resolve() / "Contents/Resources"
    output = args.output.resolve()
    sources = [source / f"{NAME}.cpp", lilu / "Library/plugin_start.cpp"]
    libkmod = sdk / "Library/x86_64/libkmod.a"
    for path in [*sources, source / f"{NAME}.hpp", source / "Info.plist", libkmod,
                 sdk / "Headers/mach/kmod.h", lilu / "Headers/plugin_start.hpp"]:
        if not path.is_file():
            raise FileNotFoundError(f"Missing build input: {path}")
    info = render_info_plist(source / "Info.plist")
    output.mkdir(parents=True, exist_ok=True)

    # As in WhateverXe's standalone builder, use the legacy kernel C++ ABI.
    # Modern deployment targets introduce DriverKit vtables and userspace imports.
    flags = [
        "xcrun", "clang++", "-arch", "x86_64", "-std=c++17", "-O2", "-g",
        "-mmacosx-version-min=10.6", "-fapple-kext", "-fno-exceptions", "-fno-rtti",
        "-fno-stack-protector", "-fno-builtin", "-fno-asynchronous-unwind-tables",
        "-mno-red-zone", "-nostdinc", "-fno-common", "-fasm-blocks",
        "-fno-non-call-exceptions", "-mmmx", "-msse", "-msse2", "-msse3",
        "-mssse3", "-mfpmath=sse", "-ftree-vectorize",
        "-DKERNEL", "-DKERNEL_PRIVATE", "-DDRIVER_PRIVATE", "-DAPPLE", "-DNeXT",
        "-D__APPLE__", "-D__MACH__", "-DAPPLE_KEXT_ASSERTIONS=1",
        f"-DPRODUCT_NAME={NAME}", f"-DMODULE_VERSION={VERSION}",
        "-I" + str(sdk / "Headers"), "-I" + str(lilu), "-I" + str(source),
        "-fdebug-compilation-dir=.", f"-ffile-prefix-map={ROOT}=/sv1-hackintosh",
        f"-ffile-prefix-map={sdk}=/MacKernelSDK", f"-ffile-prefix-map={lilu}=/Lilu",
        "-Wall", "-Wextra", "-Wno-unused-parameter", "-Wno-deprecated-declarations",
        "-Wno-vla", "-Wno-ossharedptr-misuse",
    ]

    # Build and verify in isolation before replacing an existing staged bundle.
    with tempfile.TemporaryDirectory(prefix=".intelbtpatcher-", dir=output) as directory:
        work = Path(directory)
        bundle = work / f"{NAME}.kext"
        contents = bundle / "Contents"
        (contents / "MacOS").mkdir(parents=True)
        (contents / "Info.plist").write_bytes(info)

        # Xcode normally generates this translation unit for a kext target.
        # libkmod forwards _start/_stop to Lilu via _realmain/_antimain.
        lifecycle = work / "kmod_start.cpp"
        lifecycle.write_text(f'''#include <mach/mach_types.h>
#include <mach/kmod.h>
extern "C" {{
extern kern_return_t _start(kmod_info_t *, void *);
extern kern_return_t _stop(kmod_info_t *, void *);
extern kern_return_t {NAME}_kern_start(kmod_info_t *, void *);
extern kern_return_t {NAME}_kern_stop(kmod_info_t *, void *);
__attribute__((visibility("default")))
KMOD_EXPLICIT_DECL({IDENTIFIER}, "{VERSION}", _start, _stop)
__attribute__((visibility("hidden"))) kmod_start_func_t *_realmain = {NAME}_kern_start;
__attribute__((visibility("hidden"))) kmod_stop_func_t *_antimain = {NAME}_kern_stop;
__attribute__((visibility("hidden"))) int _kext_apple_cc = __APPLE_CC__;
}}
''', encoding="utf-8")

        objects = []
        for cpp in [*sources, lifecycle]:
            obj = work / (cpp.stem + ".o")
            print(f"Compiling {cpp.name} (x86_64 RELEASE {VERSION})", flush=True)
            run([*flags, "-c", cpp, "-o", obj])
            objects.append(obj)
        executable = contents / "MacOS" / NAME
        run(["xcrun", "ld", "-arch", "x86_64", "-kext", "-undefined", "dynamic_lookup",
             "-no_fixup_chains", "-macos_version_min", "10.6", "-o", executable,
             *objects, libkmod])
        run(["xcrun", "strip", "-S", executable])
        verify(bundle)
        destination = output / bundle.name
        if destination.exists():
            shutil.rmtree(destination)
        bundle.rename(destination)
    print(f"Built {destination}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Build failed: {error}")
