"""Verify and unpack the original modular Hadamard proof archive."""

import argparse
import hashlib
from io import BytesIO
from pathlib import Path, PurePosixPath
import os
import re
import shutil
import stat
import sys
from zipfile import BadZipFile, ZipFile


ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "certificates" / "17-and-19-lean.zip"
EXPECTED_SHA256 = "6037bc6a41664c48594ed73bdf492deffc89c9c7d91f3b7c0bd71ae36ffb8642"
ENDPOINTS = ("Seventeen", "Nineteen")
RESERVED = {"CON", "PRN", "AUX", "NUL"} | {
    prefix + str(i) for prefix in ("COM", "LPT") for i in range(1, 10)
}


def hash_stream(stream):
    digest = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1 << 20), b""):
        digest.update(chunk)
    return digest.hexdigest()


def check_member(info):
    name = info.filename
    kind = stat.S_IFMT(info.external_attr >> 16)
    if name != info.orig_filename or kind not in (0, stat.S_IFREG) or info.is_dir():
        raise ValueError(f"Expected an ordinary archive member: {name!r}")
    for part in name.split("/"):
        if (not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", part)
                or part.endswith(".") or part.split(".")[0].upper() in RESERVED):
            raise ValueError(f"Unsafe archive member name: {name!r}")


def verified_members(bundle):
    names = set()
    casefolded = set()
    for info in bundle.infolist():
        check_member(info)
        name = info.filename
        if name.casefold() in casefolded:
            raise ValueError(f"Duplicate archive path: {name!r}")
        casefolded.add(name.casefold())
        names.add(name)
    for name in names:
        if any(str(parent).casefold() in casefolded for parent in PurePosixPath(name).parents):
            raise ValueError(f"Archive path used as both file and directory: {name!r}")
    if "SHA256SUMS" not in names:
        raise ValueError("The archive is missing SHA256SUMS.")
    manifest = bundle.read("SHA256SUMS")
    expected = {}
    for line in manifest.decode("ascii").splitlines():
        item = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if not item or item[2] in expected:
            raise ValueError(f"Invalid or repeated SHA256SUMS entry: {line!r}")
        expected[item[2]] = item[1]
    if set(expected) != names - {"SHA256SUMS"}:
        raise ValueError("SHA256SUMS must list every archived file except itself exactly once.")
    for name, digest in expected.items():
        with bundle.open(name) as stream:
            if hash_stream(stream) != digest:
                raise ValueError(f"Archive member failed its SHA-256 check: {name}")
    expected["SHA256SUMS"] = hashlib.sha256(manifest).hexdigest()
    return expected


def existing_path(path, directory=False):
    """Return whether the expected path exists. Reject links and file-type conflicts."""
    try:
        metadata = path.lstat()
    except FileNotFoundError:
        return False
    reparse = getattr(metadata, "st_file_attributes", 0) & getattr(
        stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400
    )
    type_matches = stat.S_ISDIR(metadata.st_mode) if directory else stat.S_ISREG(metadata.st_mode)
    if reparse or not type_matches:
        raise ValueError(f"Conflicting file type or link at {path}")
    return True


def matches_file(path, digest):
    if not existing_path(path):
        return False
    with path.open("rb") as stream:
        if hash_stream(stream) != digest:
            raise ValueError(f"Existing file differs from the archive: {path}")
    return True


def unpack(bundle, expected, destination):
    directories = {PurePosixPath(".")}
    for name in expected:
        directories.update(PurePosixPath(name).parents)
    paths = [destination / p for p in sorted(directories, key=lambda p: (len(p.parts), p.parts))]
    # Inspect the entire existing tree before creating any of the missing files.
    for directory in paths:
        existing_path(directory, directory=True)
    missing = [name for name, digest in expected.items()
               if not matches_file(destination / name, digest)]
    for directory in paths:
        directory.mkdir(exist_ok=True)
        existing_path(directory, directory=True)
    for name in missing:
        path = destination / name
        try:
            output = path.open("xb")
        except FileExistsError:
            matches_file(path, expected[name])
            continue
        with output:
            identity = os.fstat(output.fileno())
            try:
                with bundle.open(name) as source:
                    shutil.copyfileobj(source, output)
                output.flush()
            except BaseException:
                output.close()
                if path.exists() and os.path.samestat(identity, path.lstat()):
                    path.unlink()
                raise
    return len(missing)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true",
                        help="verify the archive and readable proof copies without extracting files")
    args = parser.parse_args()
    data = ARCHIVE.read_bytes()
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        raise ValueError("The proof archive does not match the published SHA-256 digest.")
    with ZipFile(BytesIO(data)) as bundle:
        expected = verified_members(bundle)
        for name in ENDPOINTS:
            proof = ROOT / "theorems" / (name + ".lean")
            if not matches_file(proof, expected["Quantum/Hadamard/" + name + ".lean"]):
                raise ValueError(f"Missing readable proof copy: {proof}")
        print(f"Verified the archive, {len(expected) - 1} manifest entries and both proof copies.")
        if not args.verify_only:
            destination = ROOT / "formal-proof"
            created = unpack(bundle, expected, destination)
            noun = "file" if created == 1 else "files"
            print(f"Created {created} {noun}. The Lake project is ready in {destination}.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, BadZipFile) as error:
        sys.exit(str(error))
