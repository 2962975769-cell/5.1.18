#!/usr/bin/env python
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ethnic_clothing.settings')
django.setup()

from django.contrib.auth import get_user_model
from clothing.models import EthnicGroup, ClothingCategory, ClothingItem
from news.models import NewsCategory, NewsArticle
from crawler.models import CrawlSource
from django.utils import timezone

CustomUser = get_user_model()

def create_superuser():
    print("创建超级用户...")
    try:
        superuser = CustomUser.objects.create_superuser(
            username='admin',
            email='admin@jinxiuzhonghua.com',
            password='admin123456',
            role='admin'
        )
        print(f"超级用户创建成功: {superuser.username} (密码: admin123456)")
    except Exception as e:
        print(f"超级用户创建失败或已存在: {e}")

def create_ethnic_groups():
    print("\n创建民族数据...")
    ethnic_data = [
        ('汉族', '汉族是中国人口最多的民族，历史悠久，文化底蕴深厚。', '中国各地', '汉服历史悠久，款式多样，具有鲜明的民族特色。汉族服饰以交领、右衽、系带为主要特征。'),
        ('藏族', '藏族主要分布在西藏、青海、四川等地，拥有独特的文化和信仰。', '西藏、青海、四川、甘肃、云南', '藏袍是藏族的传统服饰，宽体长袖，通常用羊皮或氆氇制作，适应高原气候。'),
        ('蒙古族', '蒙古族是中国北方的游牧民族，以勇敢和豪爽著称。', '内蒙古、新疆、青海、甘肃、黑龙江', '蒙古袍是蒙古族的传统服饰，长袍宽袖，便于骑马和游牧生活。'),
        ('维吾尔族', '维吾尔族主要分布在新疆，拥有独特的音乐、舞蹈和服饰文化。', '新疆', '艾德莱斯绸是维吾尔族特色面料，色彩鲜艳，图案精美，体现了西域文化特色。'),
        ('苗族', '苗族主要分布在贵州、湖南、云南等地，以银饰和刺绣闻名。', '贵州、湖南、云南、重庆、广西', '苗服以刺绣和银饰为特色，图案精美，色彩丰富，体现了苗族独特的审美。'),
        ('彝族', '彝族主要分布在四川、云南、贵州等地，拥有独特的火把节文化。', '四川、云南、贵州、广西', '查尔瓦是彝族的传统服饰，用羊毛编织而成，既保暖又美观。'),
        ('壮族', '壮族是中国人口最多的少数民族，主要分布在广西。', '广西、云南、广东、贵州', '壮锦是壮族特色工艺品，图案精美，色彩鲜艳，常用于制作服饰。'),
        ('满族', '满族主要分布在东北三省和北京等地，历史上曾建立清朝。', '辽宁、吉林、黑龙江、北京、河北', '旗装是满族的传统服饰，款式独特，影响了后来的旗袍设计。'),
        ('朝鲜族', '朝鲜族主要分布在东北三省，拥有独特的文化习俗。', '吉林、黑龙江、辽宁', '朝鲜族服饰色彩鲜艳，线条优美，体现了朝鲜族人民的审美情趣。'),
        ('回族', '回族是中国分布最广的少数民族，信仰伊斯兰教。', '宁夏、甘肃、青海、河南、河北', '回族服饰具有鲜明的宗教特色，男子戴白帽，女子戴盖头。'),
        ('傣族', '傣族主要分布在云南，以泼水节闻名于世。', '云南', '傣族服饰轻盈美观，色彩鲜艳，适应热带气候，体现了傣族人民的生活方式。'),
        ('白族', '白族主要分布在云南大理，拥有独特的建筑和服饰文化。', '云南、贵州、湖南', '白族服饰以白色为主，色彩搭配和谐，体现了白族人民的审美追求。'),
    ]
    
    created_count = 0
    for name, description, region, clothing_features in ethnic_data:
        ethnic, created = EthnicGroup.objects.get_or_create(
            name=name,
            defaults={
                'description': description,
                'region': region,
                'clothing_features': clothing_features,
            }
        )
        if created:
            created_count += 1
    
    print(f"民族数据创建完成: 新增 {created_count} 个")

def create_clothing_categories():
    print("\n创建服饰分类数据...")
    category_data = [
        ('上衣', '各种民族传统上衣服饰', None, 1),
        ('下装', '各种民族传统下装服饰', None, 2),
        ('头饰', '各种民族传统头饰饰品', None, 3),
        ('鞋履', '各种民族传统鞋履', None, 4),
        ('配饰', '各种民族传统配饰', None, 5),
    ]
    
    created_count = 0
    for name, description, parent, sort_order in category_data:
        category, created = ClothingCategory.objects.get_or_create(
            name=name,
            defaults={
                'description': description,
                'parent': parent,
                'sort_order': sort_order,
            }
        )
        if created:
            created_count += 1
    
    print(f"服饰分类创建完成: 新增 {created_count} 个")

def create_news_categories():
    print("\n创建资讯分类数据...")
    news_category_data = [
        ('行业动态', '民族服饰行业最新动态和新闻', 1),
        ('文化传承', '民族服饰文化传承与保护相关资讯', 2),
        ('设计创新', '民族服饰设计创新和时尚趋势', 3),
        ('市场分析', '民族服饰市场分析和商业资讯', 4),
        ('工艺技术', '民族服饰制作工艺和技术介绍', 5),
    ]
    
    created_count = 0
    for name, description, sort_order in news_category_data:
        category, created = NewsCategory.objects.get_or_create(
            name=name,
            defaults={
                'description': description,
                'sort_order': sort_order,
            }
        )
        if created:
            created_count += 1
    
    print(f"资讯分类创建完成: 新增 {created_count} 个")

def create_crawl_sources():
    print("\n创建采集来源数据...")
    source_data = [
        ('淘宝', 'taobao', 'https://www.taobao.com', 60, 1.0, 10),
        ('天猫', 'tmall', 'https://www.tmall.com', 60, 1.0, 10),
        ('京东', 'jd', 'https://www.jd.com', 60, 1.0, 10),
        ('拼多多', 'pinduoduo', 'https://www.pinduoduo.com', 60, 1.0, 10),
    ]
    
    created_count = 0
    for name, platform, base_url, interval, delay, max_pages in source_data:
        source, created = CrawlSource.objects.get_or_create(
            name=name,
            defaults={
                'platform': platform,
                'base_url': base_url,
                'crawl_interval_minutes': interval,
                'request_delay_seconds': delay,
                'max_pages_per_crawl': max_pages,
                'status': 'active',
            }
        )
        if created:
            created_count += 1
    
    print(f"采集来源创建完成: 新增 {created_count} 个")

def create_sample_clothing_items():
    print("\n创建示例服饰数据...")
    ethnic_groups = list(EthnicGroup.objects.all())
    categories = list(ClothingCategory.objects.all())
    
    if not ethnic_groups or not categories:
        print("缺少民族或分类数据，跳过创建示例服饰")
        return
    
    import random
    sample_items = [
        ('汉服交领右衽长袍', '传统汉族交领右衽长袍，采用优质棉麻面料，做工精细，体现了汉族服饰的经典特色。', 299.00, 499.00, '汉族服饰', '中国', 1500, 4.8, 850),
        ('藏袍传统羊皮制作', '藏族传统藏袍，采用优质羊皮制作，保暖舒适，适应高原气候，是藏族人民日常穿着的首选。', 899.00, 1299.00, '藏族服饰', '西藏', 850, 4.9, 420),
        ('蒙古袍羊毛面料', '蒙古族传统蒙古袍，采用优质羊毛面料，长袍宽袖，便于骑马和游牧生活，体现了蒙古族的豪迈气质。', 599.00, 899.00, '蒙古族服饰', '内蒙古', 650, 4.7, 320),
        ('艾德莱斯绸连衣裙', '维吾尔族特色艾德莱斯绸连衣裙，色彩鲜艳，图案精美，体现了西域文化特色，是维吾尔族女性喜爱的服饰。', 399.00, 599.00, '维吾尔族服饰', '新疆', 1200, 4.6, 680),
        ('苗服刺绣上衣', '苗族特色刺绣上衣，手工刺绣图案精美，色彩丰富，体现了苗族独特的审美和工艺水平。', 459.00, 699.00, '苗族服饰', '贵州', 980, 4.8, 550),
        ('彝族查尔瓦披风', '彝族传统查尔瓦披风，用羊毛编织而成，既保暖又美观，是彝族人民日常生活中的重要服饰。', 359.00, 499.00, '彝族服饰', '四川', 720, 4.5, 380),
        ('壮锦图案上衣', '壮族特色壮锦图案上衣，采用传统壮锦面料，图案精美，色彩鲜艳，体现了壮族独特的工艺。', 299.00, 459.00, '壮族服饰', '广西', 850, 4.6, 490),
        ('满族旗装旗袍', '满族传统旗装，款式独特，影响了后来的旗袍设计，体现了满族服饰的优雅气质。', 699.00, 999.00, '满族服饰', '北京', 650, 4.7, 360),
        ('朝鲜族传统韩服', '朝鲜族传统韩服，色彩鲜艳，线条优美，体现了朝鲜族人民的审美情趣和文化传统。', 499.00, 799.00, '朝鲜族服饰', '吉林', 580, 4.8, 320),
        ('回族礼拜服', '回族传统礼拜服，具有鲜明的宗教特色，庄重典雅，是回族人民进行宗教活动时穿着的服饰。', 199.00, 299.00, '回族服饰', '宁夏', 450, 4.5, 280),
        ('傣族泼水节服饰', '傣族泼水节特色服饰，轻盈美观，色彩鲜艳，适应热带气候，是傣族人民在泼水节期间穿着的节日盛装。', 259.00, 399.00, '傣族服饰', '云南', 920, 4.7, 520),
        ('白族传统服饰', '白族传统服饰，以白色为主，色彩搭配和谐，体现了白族人民的审美追求和文化特色。', 359.00, 529.00, '白族服饰', '云南', 580, 4.6, 310),
    ]
    
    created_count = 0
    for name, description, price, original_price, source, region, sales_count, rating, review_count in sample_items:
        ethnic = random.choice(ethnic_groups)
        category = random.choice(categories)
        
        item, created = ClothingItem.objects.get_or_create(
            name=name,
            defaults={
                'description': description,
                'ethnic_group': ethnic,
                'category': category,
                'price': price,
                'original_price': original_price,
                'source': source,
                'region': region,
                'sales_count': sales_count,
                'rating': rating,
                'review_count': review_count,
                'is_active': True,
                'is_featured': random.choice([True, False]),
                'crawl_date': timezone.now(),
            }
        )
        if created:
            created_count += 1
    
    print(f"示例服饰数据创建完成: 新增 {created_count} 件")

def create_sample_news_articles():
    print("\n创建示例资讯数据...")
    categories = list(NewsCategory.objects.all())
    
    if not categories:
        print("缺少资讯分类数据，跳过创建示例资讯")
        return
    
    admin_user = CustomUser.objects.filter(role='admin').first()
    
    sample_articles = [
        ('探索中国传统服饰的历史演变', '中国传统服饰历史悠久，从远古时期的兽皮树叶到商周时期的章服制度，再到汉唐盛世的华丽服饰，中国服饰文化经历了漫长的发展历程。本文将带您探索中国传统服饰的历史演变，了解不同时期的服饰特点和文化内涵。', '行业动态'),
        ('汉服文化的现代复兴之路', '近年来，汉服文化在年轻人中越来越受欢迎，越来越多的人开始穿着汉服参加各种活动。本文将探讨汉服文化的现代复兴之路，分析汉服复兴的原因和意义，以及汉服文化在现代社会中的发展前景。', '文化传承'),
        ('民族服饰设计的创新与发展', '随着时代的发展，民族服饰设计也在不断创新和发展。设计师们将传统元素与现代时尚相结合，创造出既具有民族特色又符合现代审美的服饰作品。本文将介绍一些优秀的民族服饰设计作品，探讨民族服饰设计的创新之路。', '设计创新'),
        ('民族服饰市场的现状与前景分析', '民族服饰市场作为一个独特的市场领域，具有广阔的发展前景。本文将分析当前民族服饰市场的现状，探讨市场发展的趋势和机遇，为从业者提供参考。', '市场分析'),
        ('苗族刺绣工艺的传承与保护', '苗族刺绣是苗族服饰文化的重要组成部分，具有悠久的历史和独特的艺术价值。然而，随着时代的变迁，苗族刺绣工艺面临着传承和保护的问题。本文将探讨苗族刺绣工艺的传承现状和保护措施。', '工艺技术'),
    ]
    
    created_count = 0
    for title, content, category_name in sample_articles:
        category = next((c for c in categories if c.name == category_name), categories[0])
        
        article, created = NewsArticle.objects.get_or_create(
            title=title,
            defaults={
                'summary': content[:200] + '...',
                'content': f'<p>{content}</p><p>这是一篇关于民族服饰的精彩文章，旨在传承和弘扬中华各民族的服饰文化。</p>',
                'category': category,
                'author': admin_user,
                'status': 'published',
                'is_featured': created_count < 2,
                'publish_date': timezone.now(),
                'view_count': 100 + created_count * 50,
                'like_count': 20 + created_count * 10,
                'tags': '民族服饰,文化传承,设计创新',
            }
        )
        if created:
            created_count += 1
    
    print(f"示例资讯数据创建完成: 新增 {created_count} 篇")

def main():
    print("=" * 60)
    print("锦绣中华 - 民族服饰数据分析与可视化平台")
    print("数据初始化脚本")
    print("=" * 60)
    
    create_superuser()
    create_ethnic_groups()
    create_clothing_categories()
    create_news_categories()
    create_crawl_sources()
    create_sample_clothing_items()
    create_sample_news_articles()
    
    print("\n" + "=" * 60)
    print("数据初始化完成！")
    print("=" * 60)
    print("\n默认管理员账户:")
    print("  用户名: admin")
    print("  密码: admin123456")
    print("\n请务必在生产环境中修改默认密码！")

if __name__ == '__main__':
    main()
