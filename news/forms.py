from django import forms
from .models import NewsArticle, NewsCategory, NewsComment

class NewsArticleForm(forms.ModelForm):
    class Meta:
        model = NewsArticle
        fields = [
            'title', 'summary', 'content', 'category',
            'cover_image', 'tags', 'source', 'source_url',
            'status', 'is_featured'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'summary': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'content': forms.Textarea(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'cover_image': forms.FileInput(attrs={'class': 'form-control'}),
            'tags': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '多个标签用逗号分隔'}),
            'source': forms.TextInput(attrs={'class': 'form-control'}),
            'source_url': forms.URLInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class NewsCategoryForm(forms.ModelForm):
    class Meta:
        model = NewsCategory
        fields = ['name', 'description', 'icon', 'sort_order']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'icon': forms.FileInput(attrs={'class': 'form-control'}),
            'sort_order': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class NewsCommentForm(forms.ModelForm):
    class Meta:
        model = NewsComment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '请输入评论内容...'
            }),
        }

class NewsFilterForm(forms.Form):
    category = forms.ModelChoiceField(
        queryset=NewsCategory.objects.all(),
        required=False,
        label='分类',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    keyword = forms.CharField(
        required=False,
        label='搜索',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '搜索资讯...'})
    )
    sort_by = forms.ChoiceField(
        choices=[
            ('-publish_date', '最新发布'),
            ('-view_count', '最多浏览'),
            ('-like_count', '最多点赞'),
        ],
        required=False,
        label='排序',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
