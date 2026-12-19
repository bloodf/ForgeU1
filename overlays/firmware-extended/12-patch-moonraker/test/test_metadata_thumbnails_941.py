"""Behavioural harness for #941 (.thumbs broken for G-code in subdirs).

Loads the ACTUAL metadata.py and file_manager.py under test with
Pillow and any Moonraker-internal imports stubbed, then drives the real
``parse_thumbnails`` and ``FileManager._handle_list_thumbs`` through
root, subfolder, nested subfolder, and directory-traversal scenarios.

    python3 test_metadata_thumbnails_941.py [<path/to/metadata.py>]

Passes when:
- the reported ``relative_path`` resolves from the G-code file's own
  directory to the thumbnail file on disk, for a root file, a one-level
  subdir, and a nested subdir,
- a file with no embedded thumbnails returns None,
- ``FileManager._handle_list_thumbs`` resolves ``../``-prefixed
  ``relative_path`` entries without a ``.thumbs/.thumbs/`` double
  prefix and rejects directory-traversal paths outside ``gcodes``, and
- the AFC thumbnail mirror preserves per-folder paths under
  ``gcodes/.thumbs/<subdir>/`` so same-named files do not collide.

Negative control (proves the harness catches the bug):

    python3 test_metadata_thumbnails_941.py <UNPATCHED metadata.py> --expect-buggy

No live printer, no flashing: everything happens in a temp dir.
Stdlib only.
"""
import ast
import asyncio
import base64
import copy
import importlib.util
import os
import pathlib
import posixpath
import re
import shutil
import sys
import tempfile
import types

PNG_RAW = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8"
    "z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)
PNG_B64 = base64.b64encode(PNG_RAW).decode()

OVERLAY_DIR = pathlib.Path(__file__).resolve().parents[1]
REPO_DIR = OVERLAY_DIR.parents[2]
EXT_PATCH_DIR = OVERLAY_DIR / "patches" / "home" / "lava" / "moonraker"
AFC_PATCH_DIR = (
    REPO_DIR / "overlays" / "mods" / "afc" / "02-patch-moonraker"
    / "patches" / "home" / "lava" / "moonraker"
)
REF_FM_DIR = pathlib.Path(
    "/tmp/u1-2.2.0-ref/moonraker/moonraker/components/file_manager"
)


def make_header(size=300, raw_bytes=PNG_RAW):
    b64 = base64.b64encode(raw_bytes).decode()
    return (
        f"; thumbnail begin {size}x{size} {len(b64)}\n"
        f"; {b64}\n"
        "; thumbnail end\n"
    )


def _apply_unified_patch(src_text, patch_text):
    """Apply a single-file unified diff with zero fuzz."""
    src_lines = src_text.splitlines(keepends=True)
    hunk_re = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
    lines = patch_text.splitlines(keepends=True)
    idx = 0
    offset = 0
    while idx < len(lines):
        m = hunk_re.match(lines[idx])
        if not m:
            idx += 1
            continue
        old_start = int(m.group(1)) - 1 + offset
        old_count = int(m.group(2) or "1")
        idx += 1
        old_chunk = []
        new_chunk = []
        while idx < len(lines) and not lines[idx].startswith("@@ "):
            hline = lines[idx]
            if hline.startswith("--- ") or hline.startswith("+++ "):
                break
            prefix = hline[0]
            body = hline[1:]
            if prefix == " ":
                old_chunk.append(body)
                new_chunk.append(body)
            elif prefix == "-":
                old_chunk.append(body)
            elif prefix == "+":
                new_chunk.append(body)
            else:
                raise ValueError(f"Unexpected diff line: {hline!r}")
            idx += 1
        if len(old_chunk) != old_count:
            raise ValueError(
                f"Hunk line count mismatch: expected {old_count}, "
                f"got {len(old_chunk)}"
            )
        pos = old_start
        if src_lines[pos:pos + old_count] != old_chunk:
            found = -1
            for cand in range(len(src_lines) - old_count + 1):
                if src_lines[cand:cand + old_count] == old_chunk:
                    if found != -1:
                        raise ValueError("Ambiguous hunk context")
                    found = cand
            if found == -1:
                raise ValueError(
                    f"Hunk failed to apply around line {old_start + 1}"
                )
            pos = found
        src_lines[pos:pos + old_count] = new_chunk
        offset += len(new_chunk) - old_count
    return "".join(src_lines)


def _build_patched_file(ref_path, rel_target, patch_dirs):
    text = ref_path.read_text(encoding="utf-8")
    for pdir in patch_dirs:
        for pfile in sorted(pdir.glob("*.patch")):
            ptext = pfile.read_text(encoding="utf-8")
            if rel_target in ptext:
                text = _apply_unified_patch(text, ptext)
    return text


# ---------------------------------------------------------------- stubs
class _Magic:
    """Attribute/callable dummy for stubbed Moonraker-internal imports."""

    def __init__(self, *args, **kwargs):
        pass

    def __call__(self, *args, **kwargs):
        return _Magic()

    def __getattr__(self, name):
        return _Magic()

    def __or__(self, other):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def _magic_module(name):
    mod = types.ModuleType(name)
    mod.__getattr__ = lambda n: _Magic()  # noqa: E731  (py3.7+ only)
    mod.__path__ = []
    return mod


class _FakeImage:
    def __init__(self, width=300, height=300):
        self.width = width
        self.height = height

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def copy(self):
        return _FakeImage(self.width, self.height)

    def thumbnail(self, size):
        self.width = min(self.width, size[0])
        self.height = min(self.height, size[1])

    def save(self, path, format=None):  # noqa: A002 - matches PIL's kwarg
        if hasattr(path, "write"):
            path.write(PNG_RAW)
            return
        with open(path, "wb") as f:
            f.write(PNG_RAW)


def _install_stubs():
    """Stub packages so metadata.py and file_manager.py load cleanly."""
    for name in (
        "moonraker",
        "moonraker.components",
        "moonraker.components.file_manager",
    ):
        if name not in sys.modules:
            sys.modules[name] = _magic_module(name)
    pil = types.ModuleType("PIL")
    pil.__path__ = []
    pil.Image = types.ModuleType("PIL.Image")
    pil.Image.open = lambda path: _FakeImage()
    sys.modules["PIL"] = pil
    sys.modules["PIL.Image"] = pil.Image


def _load_module_with_stubs(dotted, path):
    _install_stubs()
    for attempt in range(10):
        try:
            spec = importlib.util.spec_from_file_location(dotted, path)
            mod = importlib.util.module_from_spec(spec)
            sys.modules[dotted] = mod
            spec.loader.exec_module(mod)
            return mod
        except (ImportError, ModuleNotFoundError) as e:
            missing = getattr(e, "name", None) or str(e).split()[-1].strip("'")
            if missing in sys.modules:
                raise
            print(f"  [stub] import {missing} (attempt {attempt + 1})")
            parts = missing.split(".")
            for i in range(1, len(parts) + 1):
                sub = ".".join(parts[:i])
                if sub not in sys.modules:
                    sys.modules[sub] = _magic_module(sub)
    raise RuntimeError(f"could not load {path} after stubbing")


def load_metadata(path):
    with open(path) as f:
        src = f.read()
    assert "def parse_thumbnails" in src, "not a metadata.py with thumbnails"
    tree = ast.parse(src)
    cls_name = None
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and any(
            isinstance(n, ast.FunctionDef) and n.name == "parse_thumbnails"
            for n in node.body
        ):
            cls_name = node.name
            break
    assert cls_name, "no class defines parse_thumbnails"
    mod = _load_module_with_stubs(
        "moonraker.components.file_manager.metadata", path
    )
    return getattr(mod, cls_name), src


def load_file_manager(path):
    mod = _load_module_with_stubs(
        "moonraker.components.file_manager.file_manager", path
    )
    return mod.FileManager


# ------------------------------------------------------------- scenarios
def fluidd_url(root, file_subdir, relative_path):
    """Mirror Fluidd's createFileUrl + the browser's '..' normalisation."""
    filepath = f"{root}/{file_subdir}/{relative_path}" if file_subdir else \
        f"{root}/{relative_path}"
    return "/server/files/" + posixpath.normpath(filepath)


def run_case(cls, gcodes_root, subdir, expect_buggy, results):
    """One G-code file; returns its reported thumbnails."""
    name = "foo"
    file_dir = os.path.join(gcodes_root, subdir) if subdir else gcodes_root
    os.makedirs(file_dir, exist_ok=True)
    gcode_path = os.path.join(file_dir, f"{name}.gcode")
    with open(gcode_path, "w") as f:
        f.write("; test gcode\n")

    obj = cls.__new__(cls)
    obj.path = gcode_path
    obj.header_data = make_header(300)
    obj.footer_data = ""
    thumbs = obj.parse_thumbnails()
    assert thumbs, f"{subdir or '.'}: expected thumbnails, got {thumbs!r}"

    by_size = {(t["width"], t["height"]): t for t in thumbs}
    assert (300, 300) in by_size, f"{subdir or '.'}: no 300x300 thumb: {thumbs!r}"
    assert (96, 96) in by_size, (
        f"{subdir or '.'}: synthesised 96x96 missing (only 300x300 "
        f"embedded, so it must be synthesised): {thumbs!r}"
    )
    rel = os.path.relpath(file_dir, gcodes_root)
    rel = "" if rel == "." else rel
    for (w, h), thumb in sorted(by_size.items()):
        if expect_buggy and subdir:
            expected = posixpath.join(".thumbs", rel, f"{name}-{w}x{h}.png")
        elif subdir:
            ups = "/".join([".."] * len(subdir.split(os.sep)))
            expected = posixpath.join(ups, ".thumbs", rel, f"{name}-{w}x{h}.png")
        else:
            expected = posixpath.join(".thumbs", f"{name}-{w}x{h}.png")
        got = thumb["relative_path"].replace(os.sep, "/")
        check(
            results,
            f"{subdir or '.'} {w}x{h} relative_path",
            got == expected,
            f"got {got!r}, expected {expected!r}",
        )
        on_disk = os.path.normpath(os.path.join(file_dir, thumb["relative_path"]))
        exists = os.path.isfile(on_disk)
        if expect_buggy and subdir:
            check(
                results,
                f"{subdir or '.'} {w}x{h} reported path dangles (bug)",
                not exists,
                f"{on_disk} unexpectedly exists",
            )
        else:
            check(
                results,
                f"{subdir or '.'} {w}x{h} resolves to on-disk file",
                exists,
                f"{on_disk} does not exist",
            )
        url = fluidd_url("gcodes", subdir, thumb["relative_path"])
        if expect_buggy and subdir:
            want_url = (
                f"/server/files/gcodes/{subdir}/.thumbs/{rel}/"
                f"{name}-{w}x{h}.png"
            )
        else:
            want_url = (
                f"/server/files/gcodes/.thumbs/{rel + '/' if rel else ''}"
                f"{name}-{w}x{h}.png"
            )
        check(
            results,
            f"{subdir or '.'} {w}x{h} Fluidd URL",
            url == want_url,
            f"got {url}, expected {want_url}",
        )
    return thumbs


class _AsyncNoopLock:
    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False


class _FakeMetadataStore:
    def __init__(self, records):
        self._records = records
        self.reparse_calls = 0

    def get(self, key, default=None):
        val = self._records.get(key, default)
        return copy.deepcopy(val)

    def has_valid_metadata(self, key, path_info):
        return key in self._records

    def remove_file_metadata(self, key):
        return None

    def parse_metadata(self, key, path_info):
        self.reparse_calls += 1
        evt = asyncio.Event()
        evt.set()
        return evt


class _FakeWebRequest:
    def __init__(self, filename):
        self._filename = filename

    def get_str(self, key, default=""):
        if key == "filename":
            return self._filename
        return default


def run_list_thumbs_cases(fm_cls, gcodes_root, parsed_by_subdir, expect_buggy, results):
    """Drive FileManager._handle_list_thumbs on root, subdirs, and traversal."""
    records = {}
    for subdir, thumbs in parsed_by_subdir.items():
        rel_file = f"{subdir}/foo.gcode" if subdir else "foo.gcode"
        records[rel_file] = {"thumbnails": copy.deepcopy(thumbs)}

    store = _FakeMetadataStore(records)
    fm = fm_cls.__new__(fm_cls)
    fm.file_paths = {"gcodes": gcodes_root}
    fm.gcode_metadata = store
    fm.sync_lock = _AsyncNoopLock()
    fm.get_path_info = lambda target, root: {
        "size": os.path.getsize(str(target)),
        "modified": os.path.getmtime(str(target)),
    }

    for subdir in ("", "tools", os.path.join("a", "b")):
        rel_file = (
            f"{subdir.replace(os.sep, '/')}/foo.gcode" if subdir else "foo.gcode"
        )
        got_list = asyncio.run(fm._handle_list_thumbs(_FakeWebRequest(rel_file)))
        by_size = {(t["width"], t["height"]): t["thumbnail_path"] for t in got_list}
        rel_posix = subdir.replace(os.sep, "/")
        for (w, h) in ((96, 96), (300, 300)):
            want = (
                f".thumbs/{rel_posix}/foo-{w}x{h}.png"
                if rel_posix else f".thumbs/foo-{w}x{h}.png"
            )
            got = by_size.get((w, h), "")
            if expect_buggy and subdir:
                # Unpatched _handle_list_thumbs produces .thumbs/.thumbs/...
                # when given ../.thumbs/... paths from #941.
                sim_store = _FakeMetadataStore({
                    "tools/sim.gcode": {
                        "thumbnails": [{
                            "width": 300,
                            "height": 300,
                            "size": len(PNG_RAW),
                            "relative_path": "../.thumbs/tools/foo-300x300.png",
                        }]
                    }
                })
                sim_path = os.path.join(gcodes_root, "tools", "sim.gcode")
                with open(sim_path, "w") as sf:
                    sf.write("; sim\n")
                fm.gcode_metadata = sim_store
                sim_res = asyncio.run(
                    fm._handle_list_thumbs(_FakeWebRequest("tools/sim.gcode"))
                )
                fm.gcode_metadata = store
                sim_got = sim_res[0]["thumbnail_path"] if sim_res else ""
                check(
                    results,
                    f"_handle_list_thumbs {rel_file} {w}x{h} double-prefix bug",
                    sim_got == ".thumbs/.thumbs/tools/foo-300x300.png",
                    f"got {sim_got!r}",
                )
            else:
                check(
                    results,
                    f"_handle_list_thumbs {rel_file} {w}x{h} thumbnail_path",
                    got == want,
                    f"got {got!r}, expected {want!r}",
                )

    if not expect_buggy:
        check(
            results,
            "_handle_list_thumbs valid subdir thumbnails do not trigger reparse",
            store.reparse_calls == 0,
            f"reparse_calls={store.reparse_calls}",
        )

        # Traversal rejection: valid PNG sitting outside gcodes_root must never
        # be accepted or returned via relative_path traversal or absolute path.
        outside_png = os.path.join(os.path.dirname(gcodes_root), "outside.png")
        with open(outside_png, "wb") as f:
            f.write(PNG_RAW)
        trav_store = _FakeMetadataStore({
            "tools/foo.gcode": {
                "thumbnails": [
                    {
                        "width": 300,
                        "height": 300,
                        "size": len(PNG_RAW),
                        "relative_path": "../../outside.png",
                    },
                    {
                        "width": 96,
                        "height": 96,
                        "size": len(PNG_RAW),
                        "relative_path": ".thumbs/../../../outside.png",
                    },
                    {
                        "width": 32,
                        "height": 32,
                        "size": len(PNG_RAW),
                        "relative_path": outside_png,
                    },
                ]
            }
        })
        fm.gcode_metadata = trav_store
        trav_res = asyncio.run(
            fm._handle_list_thumbs(_FakeWebRequest("tools/foo.gcode"))
        )
        check(
            results,
            "_handle_list_thumbs rejects directory traversal outside gcodes",
            trav_res == [],
            f"got {trav_res!r}",
        )


def run_afc_mirror_case(tmp_root, results):
    """Verify AFC mirror writes gcodes/.thumbs/<subdir>/ without collisions."""
    ref_meta = REF_FM_DIR / "metadata.py"
    if not ref_meta.is_file() or not AFC_PATCH_DIR.is_dir():
        return
    afc_src = _build_patched_file(
        ref_meta,
        "moonraker/components/file_manager/metadata.py",
        [EXT_PATCH_DIR, AFC_PATCH_DIR],
    )
    afc_meta_path = os.path.join(tmp_root, "afc_metadata.py")
    with open(afc_meta_path, "w", encoding="utf-8") as f:
        f.write(afc_src)
    afc_cls, _ = load_metadata(afc_meta_path)

    gcodes = os.path.join(tmp_root, "afc", "gcodes")
    png_a = PNG_RAW
    # Second distinct valid PNG payload (append harmless ancillary byte after IEND
    # so byte content differs while PNG magic remains intact).
    png_b = PNG_RAW + b"\x00"

    for subdir, raw_png in (("folder_a", png_a), ("folder_b", png_b)):
        fdir = os.path.join(gcodes, subdir)
        os.makedirs(fdir, exist_ok=True)
        gpath = os.path.join(fdir, "same.gcode")
        with open(gpath, "w") as gf:
            gf.write("; afc mirror test\n")
        obj = afc_cls.__new__(afc_cls)
        obj.path = gpath
        obj.header_data = make_header(300, raw_bytes=raw_png)
        obj.footer_data = ""
        thumbs = obj.parse_thumbnails()
        assert thumbs, f"AFC {subdir}: expected thumbnails"

    mirror_a = os.path.join(gcodes, ".thumbs", "folder_a", "same-300x300.png")
    mirror_b = os.path.join(gcodes, ".thumbs", "folder_b", "same-300x300.png")
    flat_collision = os.path.join(gcodes, ".thumbs", "same-300x300.png")

    check(
        results,
        "AFC mirror creates per-folder gcodes/.thumbs/folder_a/same-300x300.png",
        os.path.isfile(mirror_a) and open(mirror_a, "rb").read() == png_a,
        f"missing or wrong bytes at {mirror_a}",
    )
    check(
        results,
        "AFC mirror creates per-folder gcodes/.thumbs/folder_b/same-300x300.png",
        os.path.isfile(mirror_b) and open(mirror_b, "rb").read() == png_b,
        f"missing or wrong bytes at {mirror_b}",
    )
    check(
        results,
        "AFC mirror does not flat-mirror subfolder files at root .thumbs",
        not os.path.exists(flat_collision),
        f"unexpected flat mirror file {flat_collision}",
    )


def check(results, label, ok, detail=""):
    results.append((label, ok, detail))
    print(f"  {'PASS' if ok else 'FAIL'}  {label}")
    if not ok and detail:
        print(f"         {detail}")


def main(argv):
    auto_tmp = None
    try:
        expect_buggy = "--expect-buggy" in argv[1:]
        pos_args = [a for a in argv[1:] if not a.startswith("-")]
        if pos_args:
            target = pos_args[0]
            sibling_fm = os.path.join(os.path.dirname(target), "file_manager.py")
            if os.path.isfile(sibling_fm):
                fm_target = sibling_fm
            elif (REF_FM_DIR / "file_manager.py").is_file():
                auto_tmp = tempfile.mkdtemp(prefix="thumbs941-fm-")
                fm_target = os.path.join(auto_tmp, "file_manager.py")
                if expect_buggy:
                    shutil.copyfile(REF_FM_DIR / "file_manager.py", fm_target)
                else:
                    fm_src = _build_patched_file(
                        REF_FM_DIR / "file_manager.py",
                        "moonraker/components/file_manager/file_manager.py",
                        [EXT_PATCH_DIR],
                    )
                    with open(fm_target, "w", encoding="utf-8") as f:
                        f.write(fm_src)
            else:
                fm_target = None
        else:
            if not (REF_FM_DIR / "metadata.py").is_file():
                print(__doc__)
                return 2
            auto_tmp = tempfile.mkdtemp(prefix="thumbs941-auto-")
            target = os.path.join(auto_tmp, "metadata.py")
            fm_target = os.path.join(auto_tmp, "file_manager.py")
            if expect_buggy:
                shutil.copyfile(REF_FM_DIR / "metadata.py", target)
                shutil.copyfile(REF_FM_DIR / "file_manager.py", fm_target)
            else:
                with open(target, "w", encoding="utf-8") as f:
                    f.write(_build_patched_file(
                        REF_FM_DIR / "metadata.py",
                        "moonraker/components/file_manager/metadata.py",
                        [EXT_PATCH_DIR],
                    ))
                with open(fm_target, "w", encoding="utf-8") as f:
                    f.write(_build_patched_file(
                        REF_FM_DIR / "file_manager.py",
                        "moonraker/components/file_manager/file_manager.py",
                        [EXT_PATCH_DIR],
                    ))

        cls, src = load_metadata(target)
        marker = "os.path.relpath(thumb_path, file_dir)"
        if expect_buggy:
            assert marker not in src, (
                "target looks PATCHED but --expect-buggy was given; "
                "run the negative control against the unpatched file"
            )
        else:
            assert marker in src, (
                "target does not contain the #941 fix "
                f"({marker!r}); run it against the patched file, or use "
                "--expect-buggy for the unpatched negative control"
            )
        print(f"loaded {cls.__name__}.parse_thumbnails from {target}")
        print(f"mode: {'NEGATIVE CONTROL (expect buggy)' if expect_buggy else 'patched'}")

        results = []
        tmp = tempfile.mkdtemp(prefix="thumbs941-")
        try:
            gcodes = os.path.join(tmp, "gcodes")
            os.makedirs(gcodes)
            parsed_by_subdir = {}
            print("case: root file")
            parsed_by_subdir[""] = run_case(cls, gcodes, "", expect_buggy, results)
            print("case: one-level subdir (tools/foo.gcode, the #941 report)")
            parsed_by_subdir["tools"] = run_case(
                cls, gcodes, "tools", expect_buggy, results
            )
            nested = os.path.join("a", "b")
            print("case: nested subdir (a/b/foo.gcode)")
            parsed_by_subdir[nested] = run_case(
                cls, gcodes, nested, expect_buggy, results
            )

            print("case: file with no thumbnails")
            obj = cls.__new__(cls)
            obj.path = os.path.join(gcodes, "plain.gcode")
            obj.header_data = "; no thumbnails here\n; filament used [g] = 10\n"
            obj.footer_data = ""
            no_thumb_result = obj.parse_thumbnails()
            check(
                results,
                "no-thumbs returns None",
                no_thumb_result is None,
                f"got {no_thumb_result!r}",
            )

            if fm_target is not None:
                print(f"case: FileManager._handle_list_thumbs ({fm_target})")
                fm_cls = load_file_manager(fm_target)
                run_list_thumbs_cases(
                    fm_cls, gcodes, parsed_by_subdir, expect_buggy, results
                )

            if not expect_buggy:
                print("case: AFC per-folder root .thumbs mirror")
                run_afc_mirror_case(tmp, results)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

        failed = [r for r in results if not r[1]]
        print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
        if failed:
            print("FAILED:")
            for label, _, detail in failed:
                print(f"  - {label}: {detail}")
            return 1
        return 0
    finally:
        if auto_tmp is not None:
            shutil.rmtree(auto_tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
