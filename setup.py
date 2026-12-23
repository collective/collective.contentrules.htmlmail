"""Installer for the collective.contentrules.htmlmail package."""

from pathlib import Path
from setuptools import setup


long_description = "\n\n".join(
    (Path(__file__).parent / filename).read_text(encoding="utf-8")
    for filename in ("README.md", "CONTRIBUTORS.rst", "CHANGES.rst")
)


setup(
    name="collective.contentrules.htmlmail",
    version="1.0a1",
    description="An add-on for Plone",
    long_description=long_description,
    long_description_content_type="text/markdown",
    # Get more from https://pypi.python.org/pypi?%3Aaction=list_classifiers
    classifiers=[
        "Environment :: Web Environment",
        "Framework :: Plone",
        "Framework :: Plone :: Addon",
        "Framework :: Plone :: 6.2",
        "Programming Language :: Python",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Programming Language :: Python :: 3.14",
        "Operating System :: OS Independent",
        "License :: OSI Approved :: GNU General Public License v2 (GPLv2)",
    ],
    keywords="Python Plone",
    author="CodeSyntax",
    author_email="ilizarazu@codesyntax.com",
    url="https://pypi.python.org/pypi/collective.contentrules.htmlmail",
    license="GPL version 2",
    package_dir={"": "src"},
    include_package_data=True,
    zip_safe=False,
    python_requires=">=3.10, <3.15",
    install_requires=[
        "setuptools",
        # -*- Extra requirements: -*-
        "plone.app.contentrules",
        "plone.app.z3cform",
        "plone.autoform",
    ],
    entry_points="""
    [z3c.autoinclude.plugin]
    target = plone
    [console_scripts]
    update_locale = collective.contentrules.htmlmail.locales.update:update_locale
    """,
)
