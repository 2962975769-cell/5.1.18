from django import forms
from .models import ClothingItem, EthnicGroup, ClothingCategory, Favorite

class ClothingItemForm(forms.ModelForm):
    class Meta:
        model = ClothingItem
        fields = [
            'name', 'description', 'ethnic_group', 'category',
            'price', 'original_price', 'image', 'source',
            'source_url', 'region', 'sales_count', 'rating',
            'review_count', 'stock', 'material', 'colors',
            'sizes', 'is_active', 'is_featured'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'ethnic_group': forms.Select(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'original_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'source': forms.TextInput(attrs={'class': 'form-control'}),
            'source_url': forms.URLInput(attrs={'class': 'form-control'}),
            'region': forms.TextInput(attrs={'class': 'form-control'}),
            'sales_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'rating': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'review_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control'}),
            'material': forms.TextInput(attrs={'class': 'form-control'}),
            'colors': forms.TextInput(attrs={'class': 'form-control'}),
            'sizes': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class EthnicGroupForm(forms.ModelForm):
    class Meta:
        model = EthnicGroup
        fields = ['name', 'description', 'region', 'clothing_features', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'region': forms.TextInput(attrs={'class': 'form-control'}),
            'clothing_features': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }

class ClothingCategoryForm(forms.ModelForm):
    class Meta:
        model = ClothingCategory
        fields = ['name', 'description', 'parent', 'icon', 'sort_order']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'parent': forms.Select(attrs={'class': 'form-control'}),
            'icon': forms.FileInput(attrs={'class': 'form-control'}),
            'sort_order': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class ClothingFilterForm(forms.Form):
    ethnic_group = forms.ModelChoiceField(
        queryset=EthnicGroup.objects.all(),
        required=False,
        label='民族',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    category = forms.ModelChoiceField(
        queryset=ClothingCategory.objects.filter(parent__isnull=True),
        required=False,
        label='分类',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    min_price = forms.DecimalField(
        required=False,
        label='最低价格',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'})
    )
    max_price = forms.DecimalField(
        required=False,
        label='最高价格',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'})
    )
    region = forms.CharField(
        required=False,
        label='地区',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '如：云南、贵州'})
    )
    sort_by = forms.ChoiceField(
        choices=[
            ('-created_at', '最新发布'),
            ('-sales_count', '销量优先'),
            ('price', '价格升序'),
            ('-price', '价格降序'),
            ('-rating', '评分优先'),
        ],
        required=False,
        label='排序方式',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    keyword = forms.CharField(
        required=False,
        label='搜索关键词',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '搜索服饰...'})
    )
