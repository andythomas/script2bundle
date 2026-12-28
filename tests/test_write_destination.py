"""Test destination selection in temporary directories."""

import sys
from pathlib import Path

import pytest

from script2bundle import ApplicationBundle, main


@pytest.mark.ci
def test_write_destination(tmp_path, monkeypatch):
    """A per-write override should not change the next write."""
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    script = tmp_path / "demo"
    script.write_bytes(b"example")
    bundle = ApplicationBundle(script)

    installed = bundle.write_bundle(destination="user")
    assert installed == tmp_path / "Applications" / "demo.app"
    assert (installed / "Contents" / "MacOS" / "demo").read_bytes() == b"example"
    assert bundle.write_bundle() == tmp_path / "demo.app"


@pytest.mark.ci
def test_destination_default(tmp_path, monkeypatch):
    """Keep the configured default and reject unknown destinations."""
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    script = tmp_path / "demo"
    script.write_bytes(b"example")
    bundle = ApplicationBundle(script)
    bundle.set_destination("user")
    with pytest.raises(ValueError):
        bundle.write_bundle(destination="unknown")
    assert bundle.write_bundle() == tmp_path / "Applications" / "demo.app"


@pytest.mark.ci
def test_absolute_executable(tmp_path, monkeypatch):
    """Honor the user destination for absolute input paths."""
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    script = tmp_path / "demo"
    script.write_bytes(b"example")
    monkeypatch.setattr(sys, "argv", ["script2bundle", "-e", str(script), "-d", "user"])
    main()
    assert (tmp_path / "Applications" / "demo.app" / "Contents" / "Info.plist").is_file()
    assert not (tmp_path / "demo.app").exists()
