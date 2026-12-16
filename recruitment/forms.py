from django import forms
from django.conf import settings

from .models import CandidateApplication, active_position_titles


class ApplicationForm(forms.ModelForm):
    position = forms.ChoiceField(choices=[], error_messages={"invalid_choice": "Choose one of the listed positions."})
    consent = forms.BooleanField(
        required=True,
        error_messages={"required": "Please confirm that you consent to HexaClicks processing your application."},
    )

    class Meta:
        model = CandidateApplication
        fields = ["full_name", "email", "phone", "city", "linkedin_url", "position", "experience",
                  "qualification", "skills", "introduction", "cover_letter", "resume"]
        widgets = {
            "skills": forms.Textarea(attrs={"rows": 2, "placeholder": "e.g. Python, Django, REST APIs, SQL"}),
            "introduction": forms.Textarea(attrs={"rows": 4, "maxlength": 1000}),
            "cover_letter": forms.Textarea(attrs={"rows": 6, "maxlength": 3000}),
            "experience": forms.NumberInput(attrs={"min": 0, "max": 50}),
            "phone": forms.TextInput(attrs={"placeholder": "+92 300 1234567", "inputmode": "tel"}),
            "linkedin_url": forms.URLInput(attrs={"placeholder": "https://www.linkedin.com/in/..."}),
            "resume": forms.ClearableFileInput(attrs={"accept": ".pdf,.doc,.docx"}),
        }
        labels = {"linkedin_url": "LinkedIn profile (optional)", "cover_letter": "Cover letter (optional)",
                  "resume": "CV / resume (optional)", "experience": "Years of experience",
                  "introduction": "Short professional introduction", "email": "Email address",
                  "qualification": "Highest qualification", "skills": "Skills", "phone": "Phone number"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["position"].choices = [("", "Select a position")] + [(p, p) for p in (active_position_titles() if len(active_position_titles()) > 1 else settings.POSITIONS)]
        self.fields["position"].label = "Position applied for"
        self.fields["qualification"].choices = [("", "Select your highest qualification")] + list(
            CandidateApplication.Qualification.choices)
        self.fields["resume"].help_text = "PDF, DOC or DOCX, up to 2 MB."
        self.fields["skills"].help_text = "Separate skills with commas."
        for name, field in self.fields.items():
            field.widget.attrs.setdefault("class", "field")
            field.widget.attrs["aria-describedby"] = f"hint_{name}"

    def validate_constraints(self):
        # The active-application rule is enforced in services.submit_application with a friendlier message.
        pass

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def submission_data(self):
        data = {k: v for k, v in self.cleaned_data.items() if k not in ("consent", "resume")}
        return data, self.cleaned_data.get("resume") or None


class TrackForm(forms.Form):
    reference = forms.CharField(max_length=20, label="Application reference",
                                widget=forms.TextInput(attrs={"placeholder": "HC-2026-0001", "class": "field"}))

    def clean_reference(self):
        return self.cleaned_data["reference"].strip().upper()


class StatusForm(forms.Form):
    status = forms.ChoiceField(choices=CandidateApplication.Status.choices)
    note = forms.CharField(required=False, max_length=300)
