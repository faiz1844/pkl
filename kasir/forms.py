from django import forms
from .models import MenuItem, MenuCategory


class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = ['category', 'name', 'price', 'stock', 'is_available']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama Menu'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Harga'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Stok'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class MenuCategoryForm(forms.ModelForm):
    class Meta:
        model = MenuCategory
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama Kategori'}),
        }
