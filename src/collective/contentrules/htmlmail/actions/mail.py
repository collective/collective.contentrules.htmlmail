"""Content rule action that sends an HTML formatted email."""

from Acquisition import aq_inner
from collective.contentrules.htmlmail import _
from collective.contentrules.htmlmail import logger
from collective.contentrules.htmlmail.widgets import SimpleHTMLFieldWidget
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr
from email.utils import make_msgid
from html import unescape
from plone.app.contentrules.actions import ActionAddForm
from plone.app.contentrules.actions import ActionEditForm
from plone.app.contentrules.actions.mail import IMailAction
from plone.app.contentrules.actions.mail import MailAction
from plone.app.contentrules.browser.formhelper import ContentRuleFormWrapper
from plone.autoform import directives
from plone.base.interfaces.controlpanel import IMailSchema
from plone.contentrules.rule.interfaces import IExecutable
from plone.contentrules.rule.interfaces import IRuleElementData
from plone.registry.interfaces import IRegistry
from plone.stringinterp.interfaces import IStringInterpolator
from Products.CMFCore.utils import getToolByName
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile
from Products.MailHost.MailHost import MailHostError
from Products.statusmessages.interfaces import IStatusMessage
from smtplib import SMTPException
from zope import schema
from zope.component import adapter
from zope.component import getUtility
from zope.globalrequest import getRequest
from zope.interface import implementer
from zope.interface import Interface
from zope.interface.interfaces import ComponentLookupError

import re


class IHTMLMailAction(IMailAction):
    """Configuration of the HTML mail content rule action.

    The action reuses the fields of the core mail action. Only the message
    field is redefined to make it clear that its content is sent as HTML.
    """

    directives.widget("message", SimpleHTMLFieldWidget)

    message = schema.Text(
        title=_("HTML body"),
        description=_(
            "The HTML content of the email. String substitutions such as "
            "${title} are applied before sending."
        ),
        required=True,
    )


@implementer(IHTMLMailAction, IRuleElementData)
class HTMLMailAction(MailAction):
    """The HTML mail action element."""

    element = "collective.contentrules.htmlmail.actions.Mail"

    @property
    def summary(self):
        return _(
            "Send HTML email to ${recipients}",
            mapping={"recipients": self.recipients},
        )


@implementer(IExecutable)
@adapter(Interface, IHTMLMailAction, Interface)
class HTMLMailActionExecutor:
    """Execute the HTML mail action."""

    def __init__(self, context, element, event):
        self.context = context
        self.element = element
        self.event = event
        registry = getUtility(IRegistry)
        self.mail_settings = registry.forInterface(IMailSchema, prefix="plone")

    def __call__(self):
        mailhost = getToolByName(aq_inner(self.context), "MailHost")
        if not mailhost:
            raise ComponentLookupError(
                "You must have a Mailhost utility to execute this action"
            )

        obj = self.event.object
        interpolator = IStringInterpolator(obj)
        source = self._source(interpolator)
        if source is None:
            return False

        recipients = self._recipients(interpolator)
        subject = self._subject(interpolator)
        html_body = interpolator(self.element.message)
        plain_body = self._plain_text(html_body)

        for recipient in recipients:
            message = self._message(html_body=html_body, plain_body=plain_body)
            try:
                # The message is serialised to a string before sending. MailHost
                # re-parses it with its CRLF policy and adds the envelope
                # headers; passing the Message object would keep the default
                # LF-only policy and break MIME parsers such as MailHog.
                mailhost.send(
                    message.as_string(),
                    mto=recipient,
                    mfrom=source,
                    subject=subject,
                    charset=self.mail_settings.email_charset,
                    immediate=not mailhost.smtp_queue,
                )
            except (MailHostError, SMTPException):
                logger.exception(
                    "Error sending HTML email from content rule to %s",
                    recipient,
                )

        return True

    def _source(self, interpolator):
        """Return the sender address, falling back to the portal one."""
        source = self.element.source
        if source:
            source = interpolator(source).strip()
        if source:
            return source

        from_address = self.mail_settings.email_from_address
        if not from_address:
            request = getRequest()
            if request:
                messages = IStatusMessage(request)
                messages.add(
                    _(
                        "Error sending HTML email from content rule. You must "
                        "provide a source address for mail actions or enter an "
                        "email in the portal properties."
                    ),
                    type="error",
                )
            return None

        from_name = (self.mail_settings.email_from_name or "").strip('"')
        return formataddr((from_name, from_address))

    def _recipients(self, interpolator):
        """Return the set of recipients configured in the action."""
        recip_string = interpolator(self.element.recipients)
        recipients = {
            address.strip() for address in recip_string.split(",") if address.strip()
        }

        if self.element.exclude_actor:
            membership = getToolByName(aq_inner(self.context), "portal_membership")
            actor_email = membership.getAuthenticatedMember().getProperty("email", "")
            if actor_email:
                recipients.discard(actor_email.strip())

        return recipients

    def _subject(self, interpolator):
        """Return the subject as a single line.

        Line breaks would allow header injection, so they are collapsed into
        spaces.
        """
        subject = interpolator(self.element.subject)
        return " ".join(subject.splitlines())

    def _plain_text(self, html_body):
        """Extract the plain text alternative from the HTML body."""
        transforms = getToolByName(aq_inner(self.context), "portal_transforms")
        try:
            converted = transforms.convertTo(
                "text/plain",
                html_body,
                mimetype="text/html",
            )
            text = converted.getData()
        except Exception:
            # Portal transforms can fail in several unrelated ways; never let
            # the plain text alternative prevent the email from being sent.
            logger.exception("Error converting the HTML body to plain text")
            return self._strip_tags(html_body)

        if isinstance(text, bytes):
            text = text.decode("utf-8", "replace")
        text = (text or "").strip()
        if not text:
            return self._strip_tags(html_body)
        return text

    @staticmethod
    def _strip_tags(html_body):
        """Fallback plain text version when no transform is available."""
        text = unescape(html_body or "")
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()

    def _message(self, html_body, plain_body):
        """Build the email message body.

        Only the body is set here. Subject, From and To are passed to
        MailHost, which encodes them with the portal email charset.
        """
        message = MIMEMultipart("alternative")
        message["Message-ID"] = make_msgid()
        message.attach(MIMEText(plain_body, "plain", "utf-8"))
        message.attach(MIMEText(html_body, "html", "utf-8"))
        return message


class HTMLMailAddForm(ActionAddForm):
    """Add form for the HTML mail action."""

    schema = IHTMLMailAction
    label = _("Add HTML mail action")
    description = _(
        "An HTML mail action sends an HTML formatted email to the configured "
        "recipients."
    )
    form_name = _("Configure element")
    Type = HTMLMailAction
    # Custom template shows the available substitutions.
    template = ViewPageTemplateFile("templates/mail.pt")


class HTMLMailAddFormView(ContentRuleFormWrapper):
    """Add view for the HTML mail action."""

    form = HTMLMailAddForm


class HTMLMailEditForm(ActionEditForm):
    """Edit form for the HTML mail action."""

    schema = IHTMLMailAction
    label = _("Edit HTML mail action")
    description = _(
        "An HTML mail action sends an HTML formatted email to the configured "
        "recipients."
    )
    form_name = _("Configure element")
    # Custom template shows the available substitutions.
    template = ViewPageTemplateFile("templates/mail.pt")


class HTMLMailEditFormView(ContentRuleFormWrapper):
    """Edit view for the HTML mail action."""

    form = HTMLMailEditForm
