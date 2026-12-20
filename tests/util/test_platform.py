import pytest

from keyring.util import platform_


@pytest.mark.skipif('platform.system() != "Linux"')
def test_platform_Linux():
    assert platform_.config_root == platform_._config_root_Linux
    assert platform_.data_root == platform_._data_root_Linux


@pytest.mark.skipif('platform.system() != "Windows"')
def test_platform_Windows():
    assert platform_.config_root == platform_._config_root_Windows
    assert platform_.data_root == platform_._data_root_Windows


@pytest.mark.parametrize(
    ('func', 'env_var', 'fallback_suffix'),
    [
        (platform_._data_root_Linux, 'XDG_DATA_HOME', '.local/share'),
        (platform_._config_root_Linux, 'XDG_CONFIG_HOME', '.config'),
    ],
)
def test_linux_xdg_relative_path_ignored(monkeypatch, tmp_path, func, env_var, fallback_suffix):
    monkeypatch.setattr(platform_.pathlib.Path, 'home', staticmethod(lambda: tmp_path))
    monkeypatch.setenv(env_var, 'relative/xdg/dir')
    assert func() == tmp_path / fallback_suffix / 'python_keyring'


@pytest.mark.parametrize(
    ('func', 'env_var'),
    [
        (platform_._data_root_Linux, 'XDG_DATA_HOME'),
        (platform_._config_root_Linux, 'XDG_CONFIG_HOME'),
    ],
)
def test_linux_xdg_absolute_path_used(monkeypatch, tmp_path, func, env_var):
    custom = tmp_path / 'custom'
    monkeypatch.setenv(env_var, str(custom))
    assert func() == custom / 'python_keyring'
