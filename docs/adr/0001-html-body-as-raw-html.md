# HTML body stored as raw HTML with a simple editor

The action lets content rule authors write the email body as HTML in a textarea enhanced with a simple TinyMCE editor and a reduced toolbar, rather than storing a `RichTextField` value, a file-based template, or an existing content item.

Email clients need table layouts and inline CSS that a full web editor can rewrite, and the body must keep `${...}` substitution tokens intact. The field therefore remains a plain string with raw HTML, and the editor is limited to basic formatting (bold, italic, lists, remove format, unlink, Plone links) plus a source-code view for editing raw HTML. A simple editor keeps the action self-contained while making basic formatting easier to author, and matches the prior HTML mail action available for Plone (EEA's `clms.addon`) without its MIME construction flaws.

**Considered options**: `RichTextField` (rejected: stores a `RichTextValue` that needs passing `.raw` to the interpolator and conflicts with existing string-based actions); a full TinyMCE toolbar (rejected: rewrites complex email HTML and exposes templates/plugins that are not suitable for email); template files shipped with the add-on (rejected: authors would need code changes to alter an email); source HTML from a content item (rejected: couples the email to content the rule may not own).

**Consequence**: authors are trusted with HTML. The action does not sanitize the body; only users with the `ManageContentRules` permission can configure it.
