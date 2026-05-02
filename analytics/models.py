from django.db import models
from django.utils.translation import gettext_lazy as _
from clothing.models import ClothingItem, EthnicGroup

class AnalyticsReport(models.Model):
    REPORT_TYPE_CHOICES = (
        ('price_distribution', '价格分布分析'),
        ('region_sales', '地区销售分析'),
        ('ethnic_classification', '民族分类分析'),
        ('sales_trend', '销售趋势分析'),
        ('price_trend', '价格趋势分析'),
        ('comprehensive', '综合分析报告'),
    )

    name = models.CharField(_('报告名称'), max_length=200)
    report_type = models.CharField(_('报告类型'), max_length=50, choices=REPORT_TYPE_CHOICES)
    description = models.TextField(_('报告描述'), blank=True, null=True)
    data = models.JSONField(_('分析数据'), default=dict)
    chart_config = models.JSONField(_('图表配置'), default=dict, blank=True, null=True)
    generated_at = models.DateTimeField(_('生成时间'), auto_now_add=True)
    generated_by = models.ForeignKey('users.CustomUser', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('生成者'))
    is_visible = models.BooleanField(_('是否可见'), default=True)

    class Meta:
        verbose_name = _('分析报告')
        verbose_name_plural = _('分析报告')
        ordering = ['-generated_at']

    def __str__(self):
        return self.name

class PriceDistribution(models.Model):
    ethnic_group = models.ForeignKey(EthnicGroup, on_delete=models.CASCADE, related_name='price_distributions', verbose_name=_('民族'), null=True, blank=True)
    price_range = models.CharField(_('价格区间'), max_length=100)
    item_count = models.IntegerField(_('商品数量'), default=0)
    min_price = models.DecimalField(_('最低价'), max_digits=10, decimal_places=2, default=0.00)
    max_price = models.DecimalField(_('最高价'), max_digits=10, decimal_places=2, default=0.00)
    avg_price = models.DecimalField(_('平均价'), max_digits=10, decimal_places=2, default=0.00)
    median_price = models.DecimalField(_('中位数价格'), max_digits=10, decimal_places=2, default=0.00)
    recorded_at = models.DateTimeField(_('记录时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('价格分布')
        verbose_name_plural = _('价格分布')
        ordering = ['-recorded_at']

    def __str__(self):
        ethnic_name = self.ethnic_group.name if self.ethnic_group else '全部'
        return f"{ethnic_name} - {self.price_range}"

class RegionSales(models.Model):
    region = models.CharField(_('地区'), max_length=200)
    ethnic_group = models.ForeignKey(EthnicGroup, on_delete=models.CASCADE, related_name='region_sales', verbose_name=_('民族'), null=True, blank=True)
    total_sales = models.BigIntegerField(_('总销量'), default=0)
    total_revenue = models.DecimalField(_('总营收'), max_digits=15, decimal_places=2, default=0.00)
    avg_price = models.DecimalField(_('平均价格'), max_digits=10, decimal_places=2, default=0.00)
    item_count = models.IntegerField(_('商品数量'), default=0)
    recorded_at = models.DateTimeField(_('记录时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('地区销售')
        verbose_name_plural = _('地区销售')
        ordering = ['-total_sales', '-recorded_at']

    def __str__(self):
        return f"{self.region} - 销量: {self.total_sales}"

class EthnicClassification(models.Model):
    ethnic_group = models.ForeignKey(EthnicGroup, on_delete=models.CASCADE, related_name='classifications', verbose_name=_('民族'))
    total_items = models.IntegerField(_('商品总数'), default=0)
    total_sales = models.BigIntegerField(_('总销量'), default=0)
    avg_price = models.DecimalField(_('平均价格'), max_digits=10, decimal_places=2, default=0.00)
    top_categories = models.JSONField(_('热门分类'), default=list, blank=True, null=True)
    top_regions = models.JSONField(_('热门地区'), default=list, blank=True, null=True)
    price_range_distribution = models.JSONField(_('价格区间分布'), default=dict, blank=True, null=True)
    recorded_at = models.DateTimeField(_('记录时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('民族分类统计')
        verbose_name_plural = _('民族分类统计')
        ordering = ['-total_items', '-recorded_at']

    def __str__(self):
        return f"{self.ethnic_group.name} - {self.total_items}件商品"

class DailyStatistics(models.Model):
    date = models.DateField(_('统计日期'), unique=True)
    total_views = models.IntegerField(_('总浏览量'), default=0)
    total_favorites = models.IntegerField(_('总收藏数'), default=0)
    total_clothing_items = models.IntegerField(_('商品总数'), default=0)
    new_clothing_items = models.IntegerField(_('新增商品数'), default=0)
    active_users = models.IntegerField(_('活跃用户数'), default=0)
    new_users = models.IntegerField(_('新增用户数'), default=0)
    total_revenue_estimate = models.DecimalField(_('预估总营收'), max_digits=15, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('每日统计')
        verbose_name_plural = _('每日统计')
        ordering = ['-date']

    def __str__(self):
        return f"{self.date} 统计数据"

class CrawlStatistics(models.Model):
    source = models.CharField(_('数据来源'), max_length=100)
    total_crawled = models.IntegerField(_('总采集数'), default=0)
    new_crawled = models.IntegerField(_('本次采集数'), default=0)
    updated_count = models.IntegerField(_('更新数'), default=0)
    failed_count = models.IntegerField(_('失败数'), default=0)
    start_time = models.DateTimeField(_('开始时间'), blank=True, null=True)
    end_time = models.DateTimeField(_('结束时间'), blank=True, null=True)
    duration_seconds = models.IntegerField(_('耗时(秒)'), default=0)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('采集统计')
        verbose_name_plural = _('采集统计')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.source} - {self.created_at}"
