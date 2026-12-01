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

## Publishing

`cattgcalls` is live on PyPI: <https://pypi.org/project/cattgcalls/>. The
current release is 3.0.1.2 (2026-12-01); 3.0.1.1 was the first upload the same
day and is superseded.

Releases go through `.github/workflows/publish.yml`, triggered by a `v*` tag,
using PyPI Trusted Publishing. The one-time pending publisher is registered
(project `cattgcalls`, owner `mrfelfel`, repo `cattgcalls`, workflow
`publish.yml`, environment `pypi`); after the first upload it is a normal
publisher. No API token exists anywhere.

The workflow, in order, checks that the tag equals `__version__`, that
`cattgcalls/cat/` is present, refuses tracked sessions/keys, installs the
package with `catethon pytest` and runs `tests/cat`, builds, runs
`twine check`, then uploads with OIDC.

Release procedure:

```bash
# 1. bump cattgcalls/__version__.py (fork revision segment, see below)
git commit -am "Release <version>"
git tag -a v<version> -m "cattgcalls <version>"
git push origin cattgcalls/main v<version>
```

A local dry run (outside the repo):

```bash
export PIP_CACHE_DIR=/Volumes/SADDISK/pip-cache TMPDIR=/Volumes/SADDISK/tmp
python -m build --outdir /Volumes/SADDISK/dist/cattgcalls
python -m twine check /Volumes/SADDISK/dist/cattgcalls/*
pip install --force-reinstall /Volumes/SADDISK/dist/cattgcalls/*.whl
```

Lessons recorded because versions are permanent:

- 3.0.1.1 declared `catethon` as an optional extra, so `pip install
  cattgcalls` installed without it and `cattgcalls.cat` raised
  `ModuleNotFoundError`. 3.0.1.2 makes catethon a required dependency. A
  clean-venv install of the published wheel is part of the checklist for that
  reason.
- A tag cannot be reused after a successful upload. If a release is wrong,
  bump the version; never delete and recreate a tag that PyPI has seen.
