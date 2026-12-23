# HTML body authored as raw HTML

The action lets content rule authors write the email body as raw HTML in a plain textarea rather than through a WYSIWYG field, a file-based template, or an existing content item.

Email clients need table layouts and inline CSS that a web editor rewrites, and the body must keep `${...}` substitution tokens intact; TinyMCE would mangle both. A raw textarea keeps the action self-contained and matches the only prior HTML mail action available for Plone (EEA's `clms.addon`), while avoiding its MIME construction flaws.

**Considered options**: WYSIWYG `RichTextField` (rejected: mangles email HTML and substitution tokens, and requires passing `.raw` to the interpolator); template files shipped with the add-on (rejected: authors would need code changes to alter an email); source HTML from a content item (rejected: couples the email to content the rule may not own).

**Consequence**: authors are trusted with HTML. The action does not sanitize the body; only users with the `ManageContentRules` permission can configure it.
