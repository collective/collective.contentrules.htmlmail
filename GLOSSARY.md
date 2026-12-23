# collective.contentrules.htmlmail

A Plone add-on whose only job is to provide a content rule action that sends an HTML formatted email.

## Language

**HTML mail action**:
A content rule action that sends one email per recipient with an HTML body and an automatically generated plain text alternative.
_Avoid_: Mail action, HTML notification

**HTML body**:
The HTML fragment authored in the action configuration and sent as the `text/html` alternative of the email.
_Avoid_: Message, template, email content

**Source**:
The sender address of the email. When left empty, the portal's "from" address is used.
_Avoid_: Sender, from address, origin

**Recipients**:
The comma-separated list of email addresses the action sends to, after string substitutions are applied.
_Avoid_: Destination, targets, subscribers

**Actor**:
The authenticated user who triggered the content rule. An action can exclude this user from its recipients.
_Avoid_: User, member, author

**Substitution**:
A `${...}` placeholder in a field of the action that is replaced with a value from the triggering content before the email is built.
_Avoid_: Variable, macro, placeholder
