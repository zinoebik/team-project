"""Statically inspect PE headers, imports, and printable ASCII strings."""

from __future__ import annotations

import argparse
import hashlib
import re
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SAMPLE = ROOT / "samples" / "task12" / "suspicious-sample.exe"
PRINTABLE_STRINGS = re.compile(rb"[\x20-\x7e]{4,}")


def render_string(value: str) -> str:
    stripped = value.rstrip(" ")
    trailing_spaces = len(value) - len(stripped)
    return stripped + r"\x20" * trailing_spaces


def read_c_string(data: bytes, offset: int) -> str:
    end = data.find(b"\0", offset)
    if end < 0:
        raise ValueError(f"Unterminated ASCII string at file offset {offset:#x}")
    return data[offset:end].decode("ascii", errors="replace")


def inspect_pe(path: Path) -> tuple[dict[str, object], dict[str, list[str]], list[str]]:
    data = path.read_bytes()
    if data[:2] != b"MZ" or len(data) < 0x40:
        raise ValueError("File does not contain a valid DOS header")

    pe_offset = struct.unpack_from("<I", data, 0x3C)[0]
    if pe_offset + 24 > len(data) or data[pe_offset : pe_offset + 4] != b"PE\0\0":
        raise ValueError("PE signature is missing or truncated")

    machine, section_count, _, _, _, optional_size, _ = struct.unpack_from(
        "<HHIIIHH", data, pe_offset + 4
    )
    optional_offset = pe_offset + 24
    if optional_offset + optional_size > len(data) or optional_size < 2:
        raise ValueError("Optional header is truncated")

    magic = struct.unpack_from("<H", data, optional_offset)[0]
    if magic == 0x20B:
        image_base = struct.unpack_from("<Q", data, optional_offset + 24)[0]
        directory_offset = optional_offset + 112
        thunk_size = 8
        ordinal_flag = 1 << 63
    elif magic == 0x10B:
        image_base = struct.unpack_from("<I", data, optional_offset + 28)[0]
        directory_offset = optional_offset + 96
        thunk_size = 4
        ordinal_flag = 1 << 31
    else:
        raise ValueError(f"Unsupported optional-header magic: {magic:#x}")

    if directory_offset + 16 > optional_offset + optional_size:
        raise ValueError("Import data directory is missing")

    entry_rva = struct.unpack_from("<I", data, optional_offset + 16)[0]
    import_rva, import_size = struct.unpack_from("<II", data, directory_offset + 8)
    sections_offset = optional_offset + optional_size
    if sections_offset + section_count * 40 > len(data):
        raise ValueError("Section table is truncated")

    sections: list[tuple[int, int, int, int]] = []
    for index in range(section_count):
        section_offset = sections_offset + index * 40
        virtual_size, virtual_address, raw_size, raw_offset = struct.unpack_from(
            "<IIII", data, section_offset + 8
        )
        sections.append(
            (virtual_address, max(virtual_size, raw_size), raw_size, raw_offset)
        )

    def rva_to_offset(rva: int) -> int:
        for virtual_address, span, raw_size, raw_offset in sections:
            if virtual_address <= rva < virtual_address + span:
                delta = rva - virtual_address
                if delta >= raw_size:
                    raise ValueError(f"RVA {rva:#x} maps to unbacked section data")
                offset = raw_offset + delta
                if offset >= len(data):
                    break
                return offset
        raise ValueError(f"RVA {rva:#x} does not map to file data")

    imports: dict[str, list[str]] = {}
    if import_rva:
        descriptor_offset = rva_to_offset(import_rva)
        while descriptor_offset + 20 <= len(data):
            original_thunk, timestamp, forwarder, name_rva, first_thunk = (
                struct.unpack_from("<IIIII", data, descriptor_offset)
            )
            if not any((original_thunk, timestamp, forwarder, name_rva, first_thunk)):
                break

            library = read_c_string(data, rva_to_offset(name_rva))
            thunk_offset = rva_to_offset(original_thunk or first_thunk)
            names: list[str] = []
            while thunk_offset + thunk_size <= len(data):
                if thunk_size == 8:
                    value = struct.unpack_from("<Q", data, thunk_offset)[0]
                else:
                    value = struct.unpack_from("<I", data, thunk_offset)[0]
                if value == 0:
                    break
                if value & ordinal_flag:
                    names.append(f"ordinal_{value & 0xFFFF}")
                else:
                    names.append(read_c_string(data, rva_to_offset(value) + 2))
                thunk_offset += thunk_size
            imports[library] = names
            descriptor_offset += 20
        else:
            raise ValueError("Import descriptor table is unterminated")

    metadata: dict[str, object] = {
        "sha256": hashlib.sha256(data).hexdigest().upper(),
        "size": len(data),
        "machine": machine,
        "optional_magic": magic,
        "entry_point": image_base + entry_rva,
        "import_directory_size": import_size,
    }
    strings = [match.decode("ascii") for match in PRINTABLE_STRINGS.findall(data)]
    return metadata, imports, strings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, default=DEFAULT_SAMPLE)
    parser.add_argument("--strings-output", type=Path)
    args = parser.parse_args()

    metadata, imports, strings = inspect_pe(args.sample)
    print(f"File: {args.sample}")
    print(f"Size: {metadata['size']} bytes")
    print(f"SHA-256: {metadata['sha256']}")
    print(f"Machine: {metadata['machine']:#06x}")
    print(f"Optional-header magic: {metadata['optional_magic']:#06x}")
    print(f"Entry point VA: {metadata['entry_point']:#018x}")
    print("Imports:")
    for library, names in imports.items():
        print(f"  {library}: {', '.join(names)}")
    print(f"Printable ASCII strings (length >= 4): {len(strings)}")

    if args.strings_output:
        args.strings_output.parent.mkdir(parents=True, exist_ok=True)
        rendered = [render_string(value) for value in strings]
        args.strings_output.write_text("\n".join(rendered) + "\n", encoding="utf-8")
        print(f"Strings written to: {args.strings_output}")


if __name__ == "__main__":
    main()
