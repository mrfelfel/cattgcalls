# Rebasing cattgcalls onto a new PyTgCalls release

The fork is a rename plus one package. A rebase should stay mechanical; if it
starts to feel like a merge, something in our code drifted into upstream files.

## What upstream we track

- Repository: <https://github.com/pytgcalls/pytgcalls> (branch `master`).
- The fork's origin is a GitHub fork of it, so `git fetch upstream` works.
- Upstream does not tag releases; `pytgcalls/__version__.py` on the release
  commit is the version marker. Record the commit and version in `FORK.md`.

## Procedure

```bash
git fetch upstream
git checkout -b rebase-<version> upstream/master

# 1. Rename the import root. Nothing else in this step.
git mv pytgcalls cattgcalls
git mv cattgcalls/pytgcalls.py cattgcalls/cattgcalls.py
git mv cattgcalls/pytgcalls_session.py cattgcalls/cattgcalls_session.py
git mv cattgcalls/mtproto/telethon_client.py cattgcalls/mtproto/catethon_client.py
# from pytgcalls -> from cattgcalls; import pytgcalls -> import cattgcalls;
# .pytgcalls import -> .cattgcalls import; ...pytgcalls_session -> ...cattgcalls_session
# getLogger('pytgcalls') -> getLogger('cattgcalls')

# 2. Repoint the Telethon dialect to catethon.
#    from telethon -> from catethon (all lines in catethon_client.py)
#    TelethonClient -> CatethonClient; Telethon -> Catethon
#    mtproto_client.py: package_name == 'telethon' -> 'catethon',
#                       .telethon_client -> .catethon_client
#    environment.py:    import telethon -> import catethon,
#                       TooOldTelethonVersion -> TooOldCatethonVersion,
#                       _REQUIRED_TELETHON_VERSION -> _REQUIRED_CATETHON_VERSION
#    scaffold.py:       _REQUIRED_TELETHON_VERSION -> _REQUIRED_CATETHON_VERSION
#    cattgcalls_session.py: update-check URL -> mrfelfel/cattgcalls,
#                       banner text -> cattgcalls

# 3. Packaging: name = "cattgcalls", packages include "cattgcalls*",
#    telethon extra -> catethon, urls, setup.py path, __version__.

# 4. Re-apply the cat/ package and tests/cat/ from the previous fork commit:
git checkout cattgcalls/main -- cattgcalls/cat tests/cat

# 5. Rebuild the tree and run the checks.
```

## Checks after a rebase

```bash
python -m pytest tests/cat -q
python -c "import cattgcalls, ntgcalls; print(cattgcalls.__version__)"
python -c "from cattgcalls import PyTgCalls; print(PyTgCalls)"
```

Then re-run the contract tests with the new ntgcalls: `tests/cat/test_cat.py`
asserts the join payload shape and the phone `Protocol` against cat-server's
parser and validator. If upstream changes either, that test is the alarm.

## If upstream renames things we renamed

- `cattgcalls/pytgcalls.py` exists only because upstream names the module after
  the package (`pytgcalls/pytgcalls.py`). If that file is renamed upstream,
  rename it to `cattgcalls/<new name>.py` and fix the relative import in
  `__init__.py` and `filters.py`.
- The Telethon adapter moving, or upstream adding a new client library, changes
  only `mtproto_client.py`'s dispatch and the import block in the adapter.

## Version policy

- Fork version = upstream version plus one trailing segment:
  upstream 3.0.1 + fork revision 1 = `3.0.1.1`. Next fork release on the same
  base: `3.0.1.2`; on upstream 3.1.0: `3.1.0.1`. Update `__version__.py`,
  `pyproject.toml` reads it dynamically.
- No PEP 440 local version identifiers (`3.0.1+cat`): PyPI rejects them on
  upload. PyPI versions are permanent; a bad release is fixed by a new one.

## Publishing (not done by this fork's creation)

The equivalent of catethon's Trusted Publishing setup would be a tag-triggered
workflow using PyPI Trusted Publishing for the distribution name `cattgcalls`
(the name is free as of 2026-12-01). Build with `python -m build` into a
directory outside the repo (e.g. `/Volumes/SADDISK/dist/cattgcalls/`), verify
`cattgcalls/cat/` is in the wheel, and dry-run against TestPyPI first.

## Never

- Do not relicense. Upstream is LGPL-3.0-or-later; `LICENSE` stays byte for
  byte, copyright notices stay, `NOTICE` records the modifications.
- Do not edit upstream modules beyond the rename and the client repoint. The
  smaller the diff touching upstream files, the smaller the next rebase.
