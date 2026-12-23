"""Update locales."""

from pathlib import Path

import logging
import re
import subprocess


logger = logging.getLogger("i18n")
logger.setLevel(logging.DEBUG)


PATTERN = r"^[a-z]{2}.*"

locale_path = Path(__file__).parent.resolve()
target_path = locale_path.parent.resolve()
domains = sorted(path.name[:-4] for path in locale_path.glob("*.pot"))

i18ndude = ["uvx", "i18ndude"]

# Ignore files that are not relevant for translations or that belong to
# another i18n domain.
DEFAULT_EXCLUDES = "*.html *json-schema*.xml"
DOMAIN_EXCLUDES = {
    # Only the rule action title and description in actions/configure.zcml
    # belong to the Plone translation domain. Do not extract Python or
    # template messages from this package into the Plone catalog.
    "plone": "*.py *.pt *.html *json-schema*.xml",
}


def locale_folder_setup(domain: str):
    languages = [path for path in locale_path.glob("*") if path.is_dir()]
    for lang_folder in languages:
        lang = lang_folder.name
        if not re.match(PATTERN, lang) or lang == "en":
            continue

        lc_messages_path = lang_folder / "LC_MESSAGES"
        lc_messages_path.mkdir(exist_ok=True)
        po_path = lc_messages_path / f"{domain}.po"
        if po_path.exists():
            continue

        cmd = [
            "msginit",
            f"--locale={lang}",
            f"--input={locale_path}/{domain}.pot",
            f"--output={po_path}",
        ]
        subprocess.call(cmd)  # noqa: S603


def _rebuild(domain: str):
    excludes = DOMAIN_EXCLUDES.get(domain, DEFAULT_EXCLUDES)
    cmd = [
        *i18ndude,
        "rebuild-pot",
        "--pot",
        str(locale_path / f"{domain}.pot"),
        "--exclude",
        excludes,
        "--create",
        domain,
        str(target_path),
    ]
    subprocess.call(cmd)  # noqa: S603


def _sync(domain: str):
    po_files = [
        str(path) for path in sorted(locale_path.glob(f"*/LC_MESSAGES/{domain}.po"))
    ]
    cmd = [
        *i18ndude,
        "sync",
        "--pot",
        str(locale_path / f"{domain}.pot"),
        *po_files,
    ]
    subprocess.call(cmd)  # noqa: S603


def main():
    for domain in domains:
        logger.info(f"Updating translations for {domain}")
        locale_folder_setup(domain)
        _rebuild(domain)
        _sync(domain)


if __name__ == "__main__":
    main()
