import os
import pathlib
import platform


def _data_root_Windows():
    root = pathlib.Path(
        os.environ.get('LOCALAPPDATA', os.environ.get('ProgramData', '.'))
    )
    return root / 'Python Keyring'


def _xdg_dir(env_var, fallback):
    value = os.environ.get(env_var)
    if value:
        path = pathlib.Path(value)
        if path.is_absolute():
            return path
    return fallback


def _data_root_Linux():
    """
    Use freedesktop.org Base Dir Specification to determine storage
    location.
    """
    fallback = pathlib.Path.home() / '.local/share'
    root = _xdg_dir('XDG_DATA_HOME', fallback)
    return root / 'python_keyring'


_config_root_Windows = _data_root_Windows


def _config_root_Linux():
    """
    Use freedesktop.org Base Dir Specification to determine config
    location.
    """
    fallback = pathlib.Path.home() / '.config'
    root = _xdg_dir('XDG_CONFIG_HOME', fallback)
    return root / 'python_keyring'


# by default, use Unix convention
data_root = globals().get('_data_root_' + platform.system(), _data_root_Linux)
config_root = globals().get('_config_root_' + platform.system(), _config_root_Linux)
