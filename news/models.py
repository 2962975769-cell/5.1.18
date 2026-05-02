from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from ckeditor.fields import RichTextField

class NewsCategory(models.Model):
    name = models.CharField(_('分类名称'), max_length=100)
    description = models.TextField(_('分类描述'), blank=True, null=True)
    icon = models.ImageField(_('分类图标'), upload_to='news/categories/', blank=True, null=True)
    sort_order = models.IntegerField(_('排序'), default=0)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('资讯分类')
        verbose_name_plural = _('资讯分类')
        ordering = ['sort_order', 'name']

    def __str__(self):
        return self.name

class NewsArticle(models.Model):
    STATUS_CHOICES = (
        ('draft', '草稿'),
        ('published', '已发布'),
        ('archived', '已归档'),
    )

    title = models.CharField(_('标题'), max_length=200)
    summary = models.TextField(_('摘要'), blank=True, null=True)
    content = RichTextField(_('内容'))
    category = models.ForeignKey(NewsCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='articles', verbose_name=_('分类'))
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='articles', verbose_name=_('作者'))
    cover_image = models.ImageField(_('封面图片'), upload_to='news/covers/', blank=True, null=True)
    tags = models.CharField(_('标签'), max_length=200, blank=True, null=True)
    source = models.CharField(_('来源'), max_length=100, blank=True, null=True)
    source_url = models.URLField(_('来源链接'), blank=True, null=True)
    status = models.CharField(_('状态'), max_length=20, choices=STATUS_CHOICES, default='draft')
    view_count = models.IntegerField(_('浏览量'), default=0)
    like_count = models.IntegerField(_('点赞数'), default=0)
    comment_count = models.IntegerField(_('评论数'), default=0)
    is_featured = models.BooleanField(_('是否推荐'), default=False)
    publish_date = models.DateTimeField(_('发布时间'), blank=True, null=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('资讯文章')
        verbose_name_plural = _('资讯文章')
        ordering = ['-publish_date', '-created_at']

    def __str__(self):
        return self.title

    def get_tags_list(self):
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',')]
        return []

class NewsComment(models.Model):
    article = models.ForeignKey(NewsArticle, on_delete=models.CASCADE, related_name='comments', verbose_name=_('文章'))
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='news_comments', verbose_name=_('用户'))
    content = models.TextField(_('评论内容'))
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies', verbose_name=_('父评论'))
    is_approved = models.BooleanField(_('是否审核通过'), default=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('资讯评论')
        verbose_name_plural = _('资讯评论')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} 评论了 {self.article.title}"

class NewsLike(models.Model):
    article = models.ForeignKey(NewsArticle, on_delete=models.CASCADE, related_name='likes', verbose_name=_('文章'))
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='news_likes', verbose_name=_('用户'))
    created_at = models.DateTimeField(_('点赞时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('资讯点赞')
        verbose_name_plural = _('资讯点赞')
        unique_together = ['article', 'user']

    def __str__(self):
        return f"{self.user.username} 点赞了 {self.article.title}"
