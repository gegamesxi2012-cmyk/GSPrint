from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Order, Product

INPUT = ("w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-base "
         "focus:border-orange-500 focus:ring-2 focus:ring-orange-200 outline-none")


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["main_image", "title", "price", "category", "available_colors", "description",
                  "filament_material", "dimensions", "extra_image", "is_active"]
        widgets = {
            "main_image": forms.ClearableFileInput(attrs={"accept": "image/*", "class": "sr-only", "id": "id_main_image"}),
            "extra_image": forms.ClearableFileInput(attrs={"accept": "image/*", "class": "text-sm"}),
            "title": forms.TextInput(attrs={"class": INPUT, "placeholder": "მაგ: დრაკონის ფიგურა"}),
            "price": forms.NumberInput(attrs={"class": INPUT, "inputmode": "decimal", "step": "0.5", "min": "0", "placeholder": "0.00"}),
            "category": forms.Select(attrs={"class": INPUT}),
            "available_colors": forms.TextInput(attrs={"class": INPUT, "placeholder": "თეთრი, წითელი, მწვანე"}),
            "description": forms.Textarea(attrs={"class": INPUT, "rows": 3}),
            "filament_material": forms.TextInput(attrs={"class": INPUT}),
            "dimensions": forms.TextInput(attrs={"class": INPUT, "placeholder": "10x10 სმ"}),
            "is_active": forms.CheckboxInput(attrs={"class": "h-5 w-5 accent-orange-600"}),
        }


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["name", "phone", "color", "comment"]
        widgets = {
            "name": forms.TextInput(attrs={"class": INPUT, "placeholder": "თქვენი სახელი", "autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"class": INPUT, "placeholder": "5XX XX XX XX", "inputmode": "tel", "autocomplete": "tel"}),
            "comment": forms.Textarea(attrs={"class": INPUT, "rows": 2, "placeholder": "კომენტარი (არასავალდებულო)"}),
        }

    def __init__(self, *args, product=None, **kwargs):
        super().__init__(*args, **kwargs)
        colors = product.colors if product else []
        if colors:
            self.fields["color"] = forms.ChoiceField(label="ფერი", choices=[(c, c) for c in colors],
                                                     widget=forms.Select(attrs={"class": INPUT}))
        else:
            self.fields["color"].required = False
            self.fields["color"].widget = forms.TextInput(attrs={"class": INPUT, "placeholder": "სასურველი ფერი"})

    def clean_phone(self):
        p = self.cleaned_data["phone"].strip()
        digits = "".join(ch for ch in p if ch.isdigit())
        if len(digits) < 9:
            raise forms.ValidationError("შეიყვანეთ სწორი ტელეფონის ნომერი")
        return p


class SuperuserLoginForm(AuthenticationForm):
    """Only superusers may sign in to the owner area."""
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_superuser:
            raise forms.ValidationError("ამ გვერდზე წვდომა მხოლოდ მფლობელს აქვს.", code="not_superuser")
