from django import forms

from .models import Board


class BoardForm(forms.ModelForm):
    class Meta:
        model = Board
        fields = ("name", "description", "is_private")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }


class SavePinForm(forms.Form):
    board = forms.ModelChoiceField(queryset=Board.objects.none(), label="Дошка")

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["board"].queryset = Board.objects.filter(owner=user)