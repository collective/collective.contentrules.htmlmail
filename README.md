<div align="center">
    <h1 align="center">collective.contentrules.htmlmail</h1>
</div>
<div align="center">

[![PyPI](https://img.shields.io/pypi/v/collective.contentrules.htmlmail)](https://pypi.org/project/collective.contentrules.htmlmail/)
[![PyPI - Python Version](https://img.shields.io/pypi/pyversions/collective.contentrules.htmlmail)](https://pypi.org/project/collective.contentrules.htmlmail/)
[![PyPI - Wheel](https://img.shields.io/pypi/wheel/collective.contentrules.htmlmail)](https://pypi.org/project/collective.contentrules.htmlmail/)
[![PyPI - License](https://img.shields.io/pypi/l/collective.contentrules.htmlmail)](https://pypi.org/project/collective.contentrules.htmlmail/)
[![PyPI - Status](https://img.shields.io/pypi/status/collective.contentrules.htmlmail)](https://pypi.org/project/collective.contentrules.htmlmail/)


[![PyPI - Plone Versions](https://img.shields.io/pypi/frameworkversions/plone/collective.contentrules.htmlmail)](https://pypi.org/project/collective.contentrules.htmlmail/)

[![CI](https://github.com/collective/collective.contentrules.htmlmail/actions/workflows/main.yml/badge.svg)](https://github.com/collective/collective.contentrules.htmlmail/actions/workflows/main.yml)
![Code Style](https://img.shields.io/badge/Code%20Style-Black-000000)

[![GitHub contributors](https://img.shields.io/github/contributors/collective/collective.contentrules.htmlmail)](https://github.com/collective/collective.contentrules.htmlmail)
[![GitHub Repo stars](https://img.shields.io/github/stars/collective/collective.contentrules.htmlmail?style=social)](https://github.com/collective/collective.contentrules.htmlmail)

</div>

An add-on for Plone

## Features ✨

- Adds a **Send HTML email** action to content rules (site-wide rules and folder rules).
- Sends a `multipart/alternative` message: the HTML body plus an automatically generated plain text alternative.
- Provides a simple TinyMCE editor with a reduced toolbar, formatting buttons, lists, links and a source-code view for the HTML body.
- Supports `${...}` substitutions in the subject, source, recipients and HTML body, with a substitution reference table in the action form.
- Sends one message per recipient and can exclude the user who triggered the rule.
- Falls back to the portal "from" address when no source is configured.
- Does not alter Plone's built-in **Send email** action; both actions can coexist.

## Usage 🚀

1. Install the `collective.contentrules.htmlmail:default` profile on your Plone site.
2. Open the content rules of the site or of a folder.
3. Add a rule, then add the **Send HTML email** action.
4. Fill in the subject, source, recipients and HTML body. Use the simple editor for basic formatting, inline CSS and `${...}` substitutions where needed.

The HTML body is sent as stored; it is not sanitized before sending. Only users with the `ManageContentRules` permission can configure the action.

## Installation 🧰

Install `collective.contentrules.htmlmail` with `pip`:

```shell
pip install collective.contentrules.htmlmail
```

Add `collective.contentrules.htmlmail` to the dependencies of your Plone project and install the
`collective.contentrules.htmlmail:default` profile.

For local development, use the provided `make` targets:

```shell
make install
make create-site
make start
```

## Contribute

- [Issue tracker](https://github.com/collective/collective.contentrules.htmlmail/issues)
- [Source code](https://github.com/collective/collective.contentrules.htmlmail/)

### Prerequisites ✅

-   An [operating system](https://6.docs.plone.org/install/create-project-cookieplone.html#prerequisites-for-installation) that runs all the requirements mentioned.
-   [uv](https://6.docs.plone.org/install/create-project-cookieplone.html#uv)
-   [Make](https://6.docs.plone.org/install/create-project-cookieplone.html#make)
-   [Git](https://6.docs.plone.org/install/create-project-cookieplone.html#git)
-   [Docker](https://docs.docker.com/get-started/get-docker/) (optional)

### Installation 🔧

1.  Clone this repository, then change your working directory.

    ```shell
    git clone git@github.com:collective/collective.contentrules.htmlmail.git
    cd collective.contentrules.htmlmail
    ```

2.  Install this code base.

    ```shell
    make install
    ```

### Add features using `plonecli` or `bobtemplates.plone`

This package provides markers as strings (`<!-- extra stuff goes here -->`) that are compatible with [`plonecli`](https://github.com/plone/plonecli) and [`bobtemplates.plone`](https://github.com/plone/bobtemplates.plone).
These markers act as hooks to add all kinds of subtemplates, including behaviors, control panels, upgrade steps, or other subtemplates from `plonecli`.

To run `plonecli` with configuration to target this package, run the following command.

```shell
make add <template_name>
```

For example, you can add a content type to your package with the following command.

```shell
make add content_type
```

You can add a behavior with the following command.

```shell
make add behavior
```

```{seealso}
You can check the list of available subtemplates in the [`bobtemplates.plone` `README.md` file](https://github.com/plone/bobtemplates.plone/?tab=readme-ov-file#provided-subtemplates).
See also the documentation of [Mockup and Patternslib](https://6.docs.plone.org/classic-ui/mockup.html) for how to build the UI toolkit for Classic UI.
```

## AI usage disclaimer ⚠️

This add-on was written with assistance from [OpenCode](https://opencode.ai/) and [DeepSeek Flash](https://www.deepseek.com/). Review and test the code in your own environment before using it in production.

## License

The project is licensed under GPLv2.

## Credits and acknowledgements 🙏

Generated using [Cookieplone (2.0.2)](https://github.com/plone/cookieplone) and [cookieplone-templates (485ff1e)](https://github.com/plone/cookieplone-templates/commit/485ff1efce22809a340ea25767fad4f6f2407a2f) on 2026-12-23 10:25:39.450300. A special thanks to all contributors and supporters!
