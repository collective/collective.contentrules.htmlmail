# Build the email with the classic MIME API

The action builds messages with `email.mime.multipart.MIMEMultipart` / `email.mime.text.MIMEText` and passes `message.as_string()` to `MailHost.send()` together with `mto`, `mfrom` and `subject`.

`MailHost._mungeHeaders()` assigns `email.header.Header` objects to `Subject`, `To` and `From`. That is incompatible with `EmailMessage`'s modern header policy, which raises `TypeError` when those headers are replaced. Setting the headers on an `EmailMessage` and letting `MailHost` derive the envelope from them avoids the crash, but `MailHost` then never applies the portal's `email_charset` setting to the headers.

The classic `Message` objects are what `MailHost` is written for. The message itself only carries the body parts and a `Message-ID`; `MailHost` adds `Subject`, `From`, `To` and `Date`, so no headers are duplicated and the portal charset is honoured.

The message must be passed as a **string**, not as an object. `Message.as_bytes()` serialises with the compat32 `linesep="\n"`, and `smtplib` only normalises line endings for strings, so an object reaches the SMTP server with LF-only lines. MailHost's string path re-parses with its `FixedMessage` policy (`linesep="\r\n"`), producing valid CRLF. MailHog (and strict MIME parsers) cannot parse the MIME tree without CRLF.

**Consequence**: do not "modernise" this to `EmailMessage`, and do not pass the `Message` object directly, without re-testing header encoding, line endings and `MailHost` compatibility.
