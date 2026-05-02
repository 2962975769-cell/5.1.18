from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from taggit.managers import TaggableManager

class EthnicGroup(models.Model):
    name = models.CharField(_('民族名称'), max_length=100, unique=True)
    description = models.TextField(_('民族描述'), blank=True, null=True)
    region = models.CharField(_('主要分布地区'), max_length=200, blank=True, null=True)
    clothing_features = models.TextField(_('服饰特点'), blank=True, null=True)
    image = models.ImageField(_('民族服饰图片'), upload_to='ethnic_groups/', blank=True, null=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('民族')
        verbose_name_plural = _('民族')
        ordering = ['name']

    def __str__(self):
        return self.name

class ClothingCategory(models.Model):
    name = models.CharField(_('分类名称'), max_length=100)
    description = models.TextField(_('分类描述'), blank=True, null=True)
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='children', verbose_name=_('父分类'))
    icon = models.ImageField(_('分类图标'), upload_to='categories/', blank=True, null=True)
    sort_order = models.IntegerField(_('排序'), default=0)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('服饰分类')
        verbose_name_plural = _('服饰分类')
        ordering = ['sort_order', 'name']

    def __str__(self):
        return self.name

class ClothingItem(models.Model):
    name = models.CharField(_('服饰名称'), max_length=200)
    description = models.TextField(_('服饰描述'), blank=True, null=True)
    ethnic_group = models.ForeignKey(EthnicGroup, on_delete=models.CASCADE, related_name='clothing_items', verbose_name=_('所属民族'))
    category = models.ForeignKey(ClothingCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='clothing_items', verbose_name=_('分类'))
    price = models.DecimalField(_('价格'), max_digits=10, decimal_places=2, default=0.00)
    original_price = models.DecimalField(_('原价'), max_digits=10, decimal_places=2, blank=True, null=True)
    image = models.ImageField(_('主图'), upload_to='clothing/', blank=True, null=True)
    source = models.CharField(_('数据来源平台'), max_length=100, default='手动录入')
    source_url = models.URLField(_('来源链接'), blank=True, null=True)
    source_id = models.CharField(_('来源平台ID'), max_length=100, blank=True, null=True)
    region = models.CharField(_('销售地区'), max_length=200, blank=True, null=True)
    sales_count = models.IntegerField(_('销量'), default=0)
    rating = models.FloatField(_('评分'), default=0.0, blank=True, null=True)
    review_count = models.IntegerField(_('评价数'), default=0)
    stock = models.IntegerField(_('库存'), default=0, blank=True, null=True)
    material = models.CharField(_('材质'), max_length=200, blank=True, null=True)
    colors = models.CharField(_('颜色'), max_length=200, blank=True, null=True)
    sizes = models.CharField(_('尺码'), max_length=200, blank=True, null=True)
    is_active = models.BooleanField(_('是否上架'), default=True)
    is_featured = models.BooleanField(_('是否推荐'), default=False)
    tags = TaggableManager(blank=True)
    crawl_date = models.DateTimeField(_('采集时间'), blank=True, null=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('服饰商品')
        verbose_name_plural = _('服饰商品')
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def get_discount_percentage(self):
        if self.original_price and self.original_price > 0:
            discount = (1 - self.price / self.original_price) * 100
            return round(discount, 1)
        return 0

class ClothingImage(models.Model):
    clothing = models.ForeignKey(ClothingItem, on_delete=models.CASCADE, related_name='images', verbose_name=_('所属服饰'))
    image = models.ImageField(_('图片'), upload_to='clothing/gallery/')
    alt_text = models.CharField(_('替代文本'), max_length=200, blank=True, null=True)
    is_primary = models.BooleanField(_('是否主图'), default=False)
    sort_order = models.IntegerField(_('排序'), default=0)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('服饰图片')
        verbose_name_plural = _('服饰图片')
        ordering = ['sort_order', 'created_at']

    def __str__(self):
        return f"{self.clothing.name} - 图片{self.id}"

class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorites', verbose_name=_('用户'))
    clothing = models.ForeignKey(ClothingItem, on_delete=models.CASCADE, related_name='favorited_by', verbose_name=_('服饰'))
    created_at = models.DateTimeField(_('收藏时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('收藏')
        verbose_name_plural = _('收藏')
        unique_together = ['user', 'clothing']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} 收藏了 {self.clothing.name}"

class BrowsingHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='browsing_history', verbose_name=_('用户'))
    clothing = models.ForeignKey(ClothingItem, on_delete=models.CASCADE, related_name='browsed_by', verbose_name=_('服饰'))
    viewed_at = models.DateTimeField(_('浏览时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('浏览历史')
        verbose_name_plural = _('浏览历史')
        ordering = ['-viewed_at']

    def __str__(self):
        return f"{self.user.username} 浏览了 {self.clothing.name}"

class PriceHistory(models.Model):
    clothing = models.ForeignKey(ClothingItem, on_delete=models.CASCADE, related_name='price_history', verbose_name=_('服饰'))
    price = models.DecimalField(_('价格'), max_digits=10, decimal_places=2)
    original_price = models.DecimalField(_('原价'), max_digits=10, decimal_places=2, blank=True, null=True)
    recorded_at = models.DateTimeField(_('记录时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('价格历史')
        verbose_name_plural = _('价格历史')
        ordering = ['-recorded_at']

    def __str__(self):
        return f"{self.clothing.name} - {self.price} ({self.recorded_at})"
