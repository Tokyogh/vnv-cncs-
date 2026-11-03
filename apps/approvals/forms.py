"""ES: Formularios reforzados para decisiones y quorum critico.

EN: Hardened forms for critical decisions and quorum changes.
"""

from django import forms

from apps.approvals.models import CriticalApprovalDecision


class CriticalApprovalDecisionForm(forms.Form):
    """ES: Exige intencion, motivo y reautenticacion de cada aprobador.

    EN: Requires intent, reason, and reauthentication from each approver.
    """

    decision = forms.ChoiceField(
        label="Decision",
        choices=CriticalApprovalDecision.Decision.choices,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    reason = forms.CharField(
        label="Justificacion",
        max_length=1000,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
    )
    current_password = forms.CharField(
        label="Contrasena actual",
        strip=False,
        widget=forms.PasswordInput(attrs={"class": "form-control", "autocomplete": "current-password"}),
    )

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_current_password(self):
        value = self.cleaned_data["current_password"]
        if not self.user or not self.user.check_password(value):
            raise forms.ValidationError("La contrasena actual no es correcta.")
        return value


class CriticalApprovalQuorumForm(forms.Form):
    """ES: Permite al Owner ajustar limites expresamente reducibles.

    EN: Allows the Owner to adjust explicitly reducible limits.
    """

    minimum_approvals = forms.IntegerField(
        label="Aprobaciones minimas",
        min_value=1,
        max_value=10,
        widget=forms.NumberInput(attrs={"class": "form-control"}),
    )
    reason = forms.CharField(
        label="Justificacion del cambio",
        max_length=500,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
    )
    current_password = forms.CharField(
        label="Contrasena actual",
        strip=False,
        widget=forms.PasswordInput(attrs={"class": "form-control", "autocomplete": "current-password"}),
    )

    def __init__(self, *args, user=None, policy=None, **kwargs):
        self.user = user
        self.policy = policy
        super().__init__(*args, **kwargs)
        if policy is not None:
            self.fields["minimum_approvals"].initial = policy.minimum_approvals
            self.fields["minimum_approvals"].min_value = policy.owner_minimum

    def clean_current_password(self):
        value = self.cleaned_data["current_password"]
        if not self.user or not self.user.check_password(value):
            raise forms.ValidationError("La contrasena actual no es correcta.")
        return value
