from django.db import models
from django.utils.translation import gettext_lazy as _

class CrawlSource(models.Model):
    PLATFORM_CHOICES = (
        ('taobao', '淘宝'),
        ('tmall', '天猫'),
        ('jd', '京东'),
        ('pinduoduo', '拼多多'),
        ('xianyu', '闲鱼'),
        ('other', '其他'),
    )

    STATUS_CHOICES = (
        ('active', '活跃'),
        ('paused', '暂停'),
        ('disabled', '禁用'),
    )

    name = models.CharField(_('来源名称'), max_length=100)
    platform = models.CharField(_('平台'), max_length=50, choices=PLATFORM_CHOICES, default='other')
    base_url = models.URLField(_('基础URL'))
    search_url_template = models.TextField(_('搜索URL模板'), blank=True, null=True)
    description = models.TextField(_('描述'), blank=True, null=True)
    crawl_interval_minutes = models.IntegerField(_('采集间隔(分钟)'), default=60)
    last_crawl_time = models.DateTimeField(_('上次采集时间'), blank=True, null=True)
    status = models.CharField(_('状态'), max_length=20, choices=STATUS_CHOICES, default='active')
    request_delay_seconds = models.FloatField(_('请求延迟(秒)'), default=1.0)
    max_pages_per_crawl = models.IntegerField(_('每次最大采集页数'), default=10)
    user_agent = models.TextField(_('User-Agent'), blank=True, null=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('采集来源')
        verbose_name_plural = _('采集来源')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_platform_display()})"

class CrawlTask(models.Model):
    STATUS_CHOICES = (
        ('pending', '待执行'),
        ('running', '执行中'),
        ('completed', '已完成'),
        ('failed', '失败'),
        ('cancelled', '已取消'),
    )

    source = models.ForeignKey(CrawlSource, on_delete=models.CASCADE, related_name='tasks', verbose_name=_('采集来源'))
    keyword = models.CharField(_('搜索关键词'), max_length=200)
    ethnic_group = models.CharField(_('目标民族'), max_length=100, blank=True, null=True)
    max_pages = models.IntegerField(_('最大页数'), default=5)
    status = models.CharField(_('状态'), max_length=20, choices=STATUS_CHOICES, default='pending')
    progress = models.IntegerField(_('进度(%)'), default=0)
    items_found = models.IntegerField(_('发现商品数'), default=0)
    items_saved = models.IntegerField(_('保存商品数'), default=0)
    error_message = models.TextField(_('错误信息'), blank=True, null=True)
    start_time = models.DateTimeField(_('开始时间'), blank=True, null=True)
    end_time = models.DateTimeField(_('结束时间'), blank=True, null=True)
    created_by = models.ForeignKey('users.CustomUser', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('创建者'))
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('采集任务')
        verbose_name_plural = _('采集任务')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.keyword} - {self.get_status_display()}"

class CrawlLog(models.Model):
    task = models.ForeignKey(CrawlTask, on_delete=models.CASCADE, related_name='logs', verbose_name=_('采集任务'), null=True, blank=True)
    source = models.ForeignKey(CrawlSource, on_delete=models.SET_NULL, related_name='logs', verbose_name=_('采集来源'), null=True, blank=True)
    level = models.CharField(_('日志级别'), max_length=20, default='info')
    message = models.TextField(_('日志内容'))
    url = models.URLField(_('请求URL'), blank=True, null=True)
    response_status = models.IntegerField(_('响应状态码'), blank=True, null=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('采集日志')
        verbose_name_plural = _('采集日志')
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.level}] {self.message[:50]}"

class RawClothingData(models.Model):
    source = models.ForeignKey(CrawlSource, on_delete=models.CASCADE, related_name='raw_data', verbose_name=_('采集来源'))
    task = models.ForeignKey(CrawlTask, on_delete=models.SET_NULL, related_name='raw_data', verbose_name=_('采集任务'), null=True, blank=True)
    source_id = models.CharField(_('来源平台ID'), max_length=100)
    source_url = models.URLField(_('来源链接'))
    raw_data = models.JSONField(_('原始数据'))
    is_processed = models.BooleanField(_('是否已处理'), default=False)
    processed_at = models.DateTimeField(_('处理时间'), blank=True, null=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('原始服饰数据')
        verbose_name_plural = _('原始服饰数据')
        ordering = ['-created_at']
        unique_together = ['source', 'source_id']

    def __str__(self):
        return f"{self.source.name} - {self.source_id}"
