
from django import forms
from .models import Pin, Tag

class PinForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        label="Теги",
        help_text="Через кому, наприклад: інтер'єр, Німеччина, Чикаго",
        widget=forms.TextInput(
            attrs={"placeholder": "тег1, тег2, тег3"}
        ),
    )

    class Meta:
        model = Pin
        fields = ("image", "title", "description")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance.pk:
            self.fields["tags_input"].initial = ", ".join(
                self.instance.tags.values_list("name", flat=True)
            )

    def save(self, commit=True):
        pin = super().save(commit=commit)

        if commit:
            self._save_tags(pin)

        return pin

    def _save_tags(self, pin):
        raw = self.cleaned_data.get("tags_input", "")

        names = {
            name.strip().lower()
            for name in raw.split(",")
            if name.strip()
        }

        tags = []

        for name in names:
            tag, _ = Tag.objects.get_or_create(name=name)
            tags.append(tag)

        pin.tags.set(tags)
