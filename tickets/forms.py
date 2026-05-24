from django import forms
from django.contrib.auth import get_user_model

from accounts.models import Profile
from tickets.models import Ticket, TicketAttachment, TicketCategory, TicketComment


User = get_user_model()


class BootstrapFormMixin:
    def _apply_bootstrap(self):
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault("class", "form-check-input")
            elif isinstance(field.widget, forms.FileInput):
                field.widget.attrs.setdefault("class", "form-control")
            else:
                field.widget.attrs.setdefault("class", "form-control")


class TicketForm(BootstrapFormMixin, forms.ModelForm):
    attachment = forms.FileField(required=False, validators=TicketAttachment._meta.get_field("file").validators)

    class Meta:
        model = Ticket
        fields = ("title", "description", "category", "priority", "status", "assigned_to")
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.fields["category"].queryset = TicketCategory.objects.filter(is_active=True)
        self.fields["assigned_to"].queryset = User.objects.filter(profile__role__in=[Profile.Role.ADMIN, Profile.Role.AGENT])
        if not user or not (user.is_staff or getattr(user.profile, "is_agent_role", False)):
            self.fields.pop("status")
            self.fields.pop("assigned_to")
        self._apply_bootstrap()


class TicketUpdateForm(TicketForm):
    pass


class CommentForm(BootstrapFormMixin, forms.ModelForm):
    attachment = forms.FileField(required=False, validators=TicketAttachment._meta.get_field("file").validators)

    class Meta:
        model = TicketComment
        fields = ("body", "is_internal")
        widgets = {"body": forms.Textarea(attrs={"rows": 3, "placeholder": "Write a reply..."})}

    def __init__(self, *args, allow_internal=False, **kwargs):
        super().__init__(*args, **kwargs)
        if not allow_internal:
            self.fields.pop("is_internal")
        self._apply_bootstrap()


class TicketFilterForm(BootstrapFormMixin, forms.Form):
    q = forms.CharField(required=False, label="Search", widget=forms.TextInput(attrs={"placeholder": "Ticket number, title, description"}))
    status = forms.ChoiceField(required=False, choices=[("", "All statuses")] + list(Ticket.Status.choices))
    priority = forms.ChoiceField(required=False, choices=[("", "All priorities")] + list(Ticket.Priority.choices))
    category = forms.ModelChoiceField(required=False, queryset=TicketCategory.objects.filter(is_active=True), empty_label="All categories")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()
