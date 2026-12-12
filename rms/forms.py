from django import forms
from django.contrib.auth.password_validation import validate_password
from .models import *
from .validators import safe_image

BASE=['name','model','specification']
FIELDS={'PR':['category','brand',*BASE,'unit','image'],'MR':['number',*BASE]}
LABELS={'name':'Item Name','number':'Material Number','purpose':'Purpose of Use','rfq':'RFQ Date','image':'Reference Image','username':'Employee ID'}

class PhotoForm(forms.ModelForm):
    def clean_image(self): return safe_image(self.cleaned_data.get('image'))

class Account(forms.ModelForm):
    password_new=forms.CharField(label='Temporary password',widget=forms.PasswordInput,required=False)
    class Meta:
        model=User
        fields=['username','full_name','department','team','role','is_active']
        labels=LABELS
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.fields['password_new'].required=not self.instance.pk
    def clean_password_new(self):
        value=self.cleaned_data['password_new']
        if value: validate_password(value,self.instance)
        return value
    def clean(self):
        data=super().clean()
        if self.instance.pk and not (data.get('is_active') and data.get('role')=='ADMIN') and not User.objects.filter(role='ADMIN',is_active=True).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Keep at least one active admin.')
        return data
    def save(self,commit=True):
        u=super().save(False)
        u.is_superuser=u.is_staff=False
        if self.cleaned_data['password_new']:
            u.set_password(self.cleaned_data['password_new'])
            u.temporary=True
        u.save()
        return u

def master_form(kind,model):
    if model==User: return Account
    return forms.modelform_factory(model,form=PhotoForm,fields=FIELDS[kind]+['active'],labels=LABELS,widgets={'image':forms.FileInput(),'specification':forms.Textarea(attrs={'rows':3})})
