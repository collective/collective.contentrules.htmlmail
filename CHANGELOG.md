# Changelog

<!--
   You should *NOT* be adding new change log entries to this file.
   You should create a file in the news directory instead.
   For helpful instructions, please see:
   https://github.com/plone/plone.releaser/blob/master/ADD-A-NEWS-ITEM.rst
-->

<!-- towncrier release notes start -->

## 1.0.0 (2026-12-23)


### Breaking

- Require Python 3.11 or newer. 
- Support Plone 6.2 only. 


### Feature

- Add Basque and Spanish translations. 
- Add a content rule action that sends an HTML formatted email, with a generated plain text alternative and `${...}` substitutions. 
- Add a simple TinyMCE editor with a reduced toolbar to the HTML mail body field. 
- Add a source-code view button to the HTML mail editor toolbar. 
- Rebrand the package as `collective.contentrules.htmlmail`. 


### Bugfix

- Fix README Markdown rendering and declare the package long description content type. 
- Translate the content rule action title and description in the Plone domain. 


### Internal

- Add GitHub Actions CI and Dependabot configuration and align project tooling with the current Cookieplone backend add-on template.
