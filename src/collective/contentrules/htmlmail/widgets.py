"""Widgets for the HTML mail content rule action."""

from copy import deepcopy
from plone.app.z3cform.utils import closest_content
from plone.app.z3cform.widgets.richtext import get_tinymce_options
from plone.app.z3cform.widgets.text import TextAreaWidget
from z3c.form.interfaces import IFieldWidget
from z3c.form.widget import FieldWidget
from zope.interface import implementer


TINYMCE_OPTIONS = {
    "theme": "silver",
    "height": 200,
    "menubar": "",
    "plugins": ["code", "lists", "plonelink"],
    "toolbar": "bold italic | bullist numlist | removeformat | unlink plonelink | code",
}


class SimpleHTMLWidget(TextAreaWidget):
    """Textarea rendered as a TinyMCE editor with a reduced toolbar."""

    pattern = "tinymce"

    def get_pattern_options(self):
        context = closest_content(self.context)
        options = get_tinymce_options(context, self.field, self.request)
        tiny = options.setdefault("tiny", {})
        tiny.update(deepcopy(TINYMCE_OPTIONS))
        return options


@implementer(IFieldWidget)
def SimpleHTMLFieldWidget(field, request):
    return FieldWidget(field, SimpleHTMLWidget(request))
