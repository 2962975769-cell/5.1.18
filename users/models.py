from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('user', '普通用户'),
        ('admin', '管理员'),
    )
    
    phone = models.CharField(_('手机号'), max_length=11, blank=True, null=True)
    avatar = models.ImageField(_('头像'), upload_to='avatars/', blank=True, null=True)
    role = models.CharField(_('角色'), max_length=20, choices=ROLE_CHOICES, default='user')
    bio = models.TextField(_('个人简介'), blank=True, null=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('用户')
        verbose_name_plural = _('用户')
        ordering = ['-created_at']

    def __str__(self):
        return self.username

    @property
    def is_admin(self):
        if self.is_superuser:
            return True
        if self.is_staff:
            return True
        return self.role == 'admin'

    def save(self, *args, **kwargs):
        if self.role == 'admin':
            self.is_staff = True
        super().save(*args, **kwargs)

class UserProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile', verbose_name=_('用户'))
    address = models.CharField(_('地址'), max_length=255, blank=True, null=True)
    favorite_ethnic_groups = models.CharField(_('喜欢的民族'), max_length=255, blank=True, null=True)
    browsing_history = models.TextField(_('浏览历史'), blank=True, null=True)
    
    class Meta:
        verbose_name = _('用户资料')
        verbose_name_plural = _('用户资料')

    def __str__(self):
        return f"{self.user.username}的资料"
