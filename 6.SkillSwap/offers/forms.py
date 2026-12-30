from django import forms
from.models import Offer
from.models import OfferReview

class ContactForm(forms.Form):
    name = forms.CharField(
        label='Имя',
        max_length=100,
        min_length=1,
        widget=forms.TextInput(attrs={'placeholder':'Enter your name'})
    )
    email = forms.EmailField(
        label='Почта',
        widget=forms.EmailInput(attrs={'placeholder':'Enter your email'}))

    message = forms.CharField(
        label="Сообщение",
        widget=forms.Textarea(attrs={'placeholder':'Enter your message', 'rows':'5'}),
    )





class OfferForm(forms.ModelForm):
    class Meta:
        model = Offer
        fields = ['title','content', 'category', 'tags', 'format', 'level', 'offer_image']

        labels = {

            'title': "Title",
            'content': "Content",
            'category': "Category",
            'tag': "Tags",
            'offer_image': "Offer Image",
            'format': "Format",
            'level': "Level"
        }




        widgets = {

            "title": forms.TextInput(),
            'content': forms.Textarea(attrs={'rows':6}),
            'category':forms.Select(), 
            'tags':forms.SelectMultiple(),
            'format': forms.Select(
                choices=[('Online','Online'), ('Offline', 'Offline')]),
            'level': forms.Select(choices=[
            
                ('Beginner', 'Beginner'), 
                ('Intermediate','Intermediate'),
                ('Advanced','Advanced'),
            
            ])

        }

                                                                                   
        




 

def clean_title(self):
    title = self.cleaned_data['title'].strip()
    if title.lower().startswith('test'):
        raise forms.ValidationError("Title should not start with 'test'")
    return title




class OfferReviewForm(forms.ModelForm):
    RATING_CHOICES = [
        (5, '5'),
        (4, '4'),
        (3, '3'),
        (2, '2'),
        (1, '1'),
    ]

    rating = forms.TypedChoiceField(
        choices=RATING_CHOICES,
        coerce=int,
        widget=forms.RadioSelect,
    )

    class Meta:
        model = OfferReview
        fields = ["rating", "comment"]
        widgets = {
            "comment": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Share your experience with this skill swap...",
                }
            ),
        }

