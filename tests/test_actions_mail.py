"""Tests for the HTML mail content rule action."""

from collective.contentrules.htmlmail.actions.mail import HTMLMailAction
from collective.contentrules.htmlmail.actions.mail import HTMLMailAddForm
from collective.contentrules.htmlmail.actions.mail import HTMLMailEditForm
from email import message_from_bytes
from email.header import decode_header
from email.header import make_header
from plone.app.contentrules.rule import Rule
from plone.app.testing import login
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.app.testing import TEST_USER_NAME
from plone.contentrules.engine.interfaces import IRuleStorage
from plone.contentrules.rule.interfaces import IExecutable
from plone.contentrules.rule.interfaces import IRuleAction
from plone.registry.interfaces import IRegistry
from zope.component import getMultiAdapter
from zope.component import getUtility
from zope.interface import implementer
from zope.interface.interfaces import IObjectEvent

import pytest


ACTION_NAME = "collective.contentrules.htmlmail.actions.Mail"


@implementer(IObjectEvent)
class DummyEvent:
    """Minimal event with the object the rule was triggered on."""

    def __init__(self, obj):
        self.object = obj


@pytest.fixture()
def content(portal):
    login(portal, TEST_USER_NAME)
    setRoles(portal, TEST_USER_ID, ["Manager"])
    portal.invokeFactory("Folder", "test-content", title="Content title")
    return portal["test-content"]


@pytest.fixture()
def action():
    action = HTMLMailAction()
    action.subject = "New content: ${title}"
    action.source = "sender@example.com"
    action.recipients = "one@example.com, two@example.com"
    action.message = "<p>Hello <b>${title}</b></p>"
    action.exclude_actor = False
    return action


def execute(portal, content, action):
    executor = getMultiAdapter((portal, action, DummyEvent(content)), IExecutable)
    return executor()


def sent_messages(portal):
    return [message_from_bytes(raw) for raw in portal.MailHost.messages]


def decoded(value):
    return str(make_header(decode_header(value)))


class TestActionRegistration:
    def test_action_is_registered(self):
        element = getUtility(IRuleAction, name=ACTION_NAME)
        assert element.addview == ACTION_NAME
        assert element.editview == "edit"
        assert element.factory is HTMLMailAction

    def test_element_identifier_does_not_shadow_core_mail(self):
        assert HTMLMailAction.element == ACTION_NAME
        assert getUtility(IRuleAction, name="plone.actions.Mail") is not None

    def test_add_form_view(self, portal):
        storage = getUtility(IRuleStorage)
        storage["test-rule"] = Rule()
        rule = portal.restrictedTraverse("++rule++test-rule")
        adding = getMultiAdapter((rule, portal.REQUEST), name="+action")
        addview = getMultiAdapter((adding, portal.REQUEST), name=ACTION_NAME)
        assert isinstance(addview.form_instance, HTMLMailAddForm)

    def test_add_form_creates_action(self, portal):
        storage = getUtility(IRuleStorage)
        storage["test-rule"] = Rule()
        rule = portal.restrictedTraverse("++rule++test-rule")
        adding = getMultiAdapter((rule, portal.REQUEST), name="+action")
        addview = getMultiAdapter((adding, portal.REQUEST), name=ACTION_NAME)
        form = addview.form_instance
        form.update()
        form.createAndAdd(
            data={
                "subject": "Subject",
                "source": "sender@example.com",
                "recipients": "recipient@example.com",
                "message": "<p>Hello</p>",
                "exclude_actor": False,
            }
        )
        assert isinstance(rule.actions[0], HTMLMailAction)

    def test_edit_form_view(self, portal):
        action = HTMLMailAction()
        editview = getMultiAdapter((action, portal.REQUEST), name="edit")
        assert isinstance(editview.form_instance, HTMLMailEditForm)

    def test_add_form_uses_simple_tinymce_widget(self, portal):
        storage = getUtility(IRuleStorage)
        storage["test-rule"] = Rule()
        rule = portal.restrictedTraverse("++rule++test-rule")
        adding = getMultiAdapter((rule, portal.REQUEST), name="+action")
        addview = getMultiAdapter((adding, portal.REQUEST), name=ACTION_NAME)
        form = addview.form_instance
        form.update()

        widget = form.widgets["message"]

        assert widget.pattern == "tinymce"
        options = widget.get_pattern_options()
        assert (
            options["tiny"]["toolbar"]
            == "bold italic | bullist numlist | removeformat | unlink plonelink | code"
        )
        assert "code" in options["tiny"]["plugins"]
        assert "lists" in options["tiny"]["plugins"]
        assert "plonelink" in options["tiny"]["plugins"]
        rendered = widget.render()
        assert "pat-tinymce" in rendered
        assert "data-pat-tinymce" in rendered


class TestActionExecutor:
    def test_sends_multipart_alternative_to_each_recipient(
        self, portal, content, action
    ):
        assert execute(portal, content, action) is True

        messages = sent_messages(portal)
        assert len(messages) == 2
        assert sorted(str(message["To"]) for message in messages) == [
            "one@example.com",
            "two@example.com",
        ]

        message = messages[0]
        assert message.get_content_type() == "multipart/alternative"
        plain, html = message.get_payload()
        assert plain.get_content_type() == "text/plain"
        assert html.get_content_type() == "text/html"
        assert plain.get_content_charset() == "utf-8"
        assert html.get_content_charset() == "utf-8"
        assert "Content title" in plain.get_payload(decode=True).decode("utf-8")
        assert "<b>Content title</b>" in html.get_payload(decode=True).decode("utf-8")
        assert len(message.get_all("Subject")) == 1
        assert len(message.get_all("To")) == 1
        assert len(message.get_all("From")) == 1

    def test_raw_message_uses_crlf_line_endings(self, portal, content, action):
        """SMTP requires CRLF; MailHog cannot parse the MIME tree otherwise."""
        execute(portal, content, action)

        raw = portal.MailHost.messages[0]
        assert b"\r\n\r\n" in raw
        assert b"\n\n" not in raw
        assert b"\n" not in raw.replace(b"\r\n", b"")

    def test_sets_subject_from_and_message_id(self, portal, content, action):
        execute(portal, content, action)

        message = sent_messages(portal)[0]
        assert decoded(message["Subject"]) == "New content: Content title"
        assert message["From"] == "sender@example.com"
        assert message["Message-ID"]

    def test_uses_portal_sender_when_source_is_empty(self, portal, content, action):
        action.source = ""

        execute(portal, content, action)

        message = sent_messages(portal)[0]
        assert "noreply@example.com" in message["From"]

    def test_fails_without_source_or_portal_sender(self, portal, content, action):
        action.source = ""
        registry = getUtility(IRegistry)
        registry["plone.email_from_address"] = ""

        assert execute(portal, content, action) is False
        assert portal.MailHost.messages == []

    def test_exclude_actor(self, portal, content, action):
        login(portal, TEST_USER_NAME)
        membership = portal.portal_membership
        membership.getAuthenticatedMember().setProperties(email="one@example.com")
        action.exclude_actor = True

        execute(portal, content, action)

        messages = sent_messages(portal)
        assert len(messages) == 1
        assert str(messages[0]["To"]) == "two@example.com"

    def test_plain_text_fallback_when_transform_fails(
        self, portal, content, action, monkeypatch
    ):
        def broken_transform(*args, **kwargs):
            raise RuntimeError("transform unavailable")

        monkeypatch.setattr(portal.portal_transforms, "convertTo", broken_transform)

        execute(portal, content, action)

        plain = sent_messages(portal)[0].get_payload()[0]
        text = plain.get_payload(decode=True).decode("utf-8")
        assert "Hello" in text
        assert "<b>" not in text

    def test_skips_empty_recipients(self, portal, content, action):
        action.recipients = "one@example.com,,  ,"

        execute(portal, content, action)

        assert len(sent_messages(portal)) == 1

    def test_non_ascii_subject_and_body(self, portal, content, action):
        content.title = "Càrtella"
        action.subject = "Novetat: ${title}"

        execute(portal, content, action)

        message = sent_messages(portal)[0]
        assert decoded(message["Subject"]) == "Novetat: Càrtella"
        html = message.get_payload()[1].get_payload(decode=True).decode("utf-8")
        assert "<b>Càrtella</b>" in html
