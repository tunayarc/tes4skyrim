"""The language the player's Skyrim runs in, and the code page it reads plugin text in.

Skyrim.ini's `[General] sLanguage` names the language. A plugin's text is
read in that language's code page: Windows-1252 for English, UTF-8 for every
other language, as xEdit's Skyrim SE defaults have it. A plugin whose source
text is not Windows-1252 is UTF-8 in English too, where cp1252 has no letters
for it.

See: docs/commentary/tes4_export_text_encoding.md#writing-skyrim-text
"""

import configparser
import functools
import os
from pathlib import Path

#: Where the install's language is set, and what an unset one reads as.
LANGUAGE_INI = Path.home() / 'Documents' / 'My Games' / 'Skyrim Special Edition' / 'Skyrim.ini'
DEFAULT_LANGUAGE = 'english'

#: The code page English Skyrim's own text is in.
ENGLISH_CODEC = 'cp1252'

#: Carries the plugin's source code page into the import's worker processes.
SOURCE_CODEC_ENV = 'TESCONV_PLUGIN_SOURCE_CODEC'


@functools.lru_cache(maxsize=None)
def language() -> str:
    """Skyrim.ini's `[General] sLanguage`, lowercased, else English."""
    ini = configparser.ConfigParser(strict=False, interpolation=None)
    try:
        ini.read(LANGUAGE_INI, encoding='utf-8')
    except (configparser.Error, UnicodeDecodeError):
        return DEFAULT_LANGUAGE
    return ini.get('General', 'sLanguage', fallback=DEFAULT_LANGUAGE).strip().lower() \
        or DEFAULT_LANGUAGE


def set_source_codec(codec: str) -> None:
    """Name the source code page of the plugin every later string belongs to."""
    os.environ[SOURCE_CODEC_ENV] = codec


def text_codec() -> str:
    """The code page to write plugin text in: cp1252 for Western text in English, else UTF-8."""
    western = os.environ.get(SOURCE_CODEC_ENV, ENGLISH_CODEC) == ENGLISH_CODEC
    return ENGLISH_CODEC if western and language() == DEFAULT_LANGUAGE else 'utf-8'
