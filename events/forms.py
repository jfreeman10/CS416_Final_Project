from django import forms
from .models import Comment


class CommentForm(forms.ModelForm):
    text = forms.CharField(label='Comment', max_length=1000, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}))

    class Meta:
        model = Comment
        fields = ['text']
