import requests
from bs4 import BeautifulSoup
import time
import random
from datetime import datetime
from django.utils import timezone
from .models import CrawlSource, CrawlTask, CrawlLog, RawClothingData

class BaseCrawler:
    def __init__(self, source: CrawlSource):
        self.source = source
        self.session = requests.Session()
        self.headers = self._get_headers()
        self.delay = source.request_delay_seconds

    def _get_headers(self):
        default_user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        user_agent = self.source.user_agent or default_user_agent
        return {
            'User-Agent': user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }

    def _random_delay(self):
        delay = self.delay * (0.5 + random.random())
        time.sleep(delay)

    def _log(self, level, message, task=None, url=None, status=None):
        CrawlLog.objects.create(
            task=task,
            source=self.source,
            level=level,
            message=message,
            url=url,
            response_status=status
        )

    def fetch_page(self, url, params=None):
        try:
            self._random_delay()
            response = self.session.get(
                url,
                headers=self.headers,
                params=params,
                timeout=30
            )
            response.raise_for_status()
            self._log('info', f'成功获取页面: {url}', url=url, status=response.status_code)
            return response
        except requests.RequestException as e:
            self._log('error', f'获取页面失败: {str(e)}', url=url)
            return None

    def parse_clothing_items(self, html):
        raise NotImplementedError("子类必须实现parse_clothing_items方法")

    def crawl_search(self, keyword, max_pages=5):
        raise NotImplementedError("子类必须实现crawl_search方法")

class MockCrawler(BaseCrawler):
    def generate_mock_data(self, keyword, page=1, count=20):
        ethnic_groups = ['汉族', '藏族', '蒙古族', '维吾尔族', '苗族', '彝族', '壮族', '满族']
        regions = ['云南', '贵州', '四川', '西藏', '内蒙古', '新疆', '广西', '湖南', '青海']
        
        mock_items = []
        for i in range(count):
            ethnic = random.choice(ethnic_groups)
            region = random.choice(regions)
            price = round(random.uniform(50, 2000), 2)
            original_price = round(price * random.uniform(1.2, 2.0), 2)
            
            item = {
                'source_id': f'mock_{int(time.time())}_{page}_{i}',
                'source_url': f'https://example.com/item/{page}_{i}',
                'name': f'{ethnic}传统{keyword} - 款式{page*count + i + 1}',
                'description': f'这是一款精美的{ethnic}传统{keyword}，采用传统工艺制作，具有浓郁的民族特色。',
                'price': price,
                'original_price': original_price,
                'ethnic_group': ethnic,
                'region': region,
                'sales_count': random.randint(10, 10000),
                'rating': round(random.uniform(3.5, 5.0), 1),
                'review_count': random.randint(5, 5000),
                'material': random.choice(['棉麻', '丝绸', '羊毛', '涤纶', '混纺']),
                'colors': ','.join(random.sample(['红色', '蓝色', '绿色', '黄色', '白色', '黑色'], 3)),
                'sizes': ','.join(random.sample(['S', 'M', 'L', 'XL', 'XXL'], 4)),
                'image_url': None,
                'source': self.source.name,
                'crawl_date': timezone.now().isoformat(),
            }
            mock_items.append(item)
        return mock_items

    def parse_clothing_items(self, html):
        return []

    def crawl_search(self, keyword, max_pages=5, task=None):
        all_items = []
        
        for page in range(1, max_pages + 1):
            self._log('info', f'正在采集第 {page} 页数据，关键词: {keyword}', task=task)
            
            items = self.generate_mock_data(keyword, page, count=random.randint(15, 30))
            all_items.extend(items)
            
            if task:
                task.progress = int((page / max_pages) * 100)
                task.items_found = len(all_items)
                task.save()
        
        return all_items

class CrawlerEngine:
    _crawler_classes = {
        'mock': MockCrawler,
        'taobao': MockCrawler,
        'tmall': MockCrawler,
        'jd': MockCrawler,
        'pinduoduo': MockCrawler,
    }

    @classmethod
    def get_crawler(cls, source: CrawlSource):
        crawler_class = cls._crawler_classes.get(source.platform, MockCrawler)
        return crawler_class(source)

    @classmethod
    def execute_task(cls, task: CrawlTask):
        if task.status not in ['pending', 'cancelled']:
            return
        
        task.status = 'running'
        task.start_time = timezone.now()
        task.save()

        try:
            crawler = cls.get_crawler(task.source)
            crawler._log('info', f'开始执行采集任务: {task.keyword}', task=task)
            
            items = crawler.crawl_search(task.keyword, max_pages=task.max_pages, task=task)
            
            saved_count = 0
            for item in items:
                try:
                    raw_data, created = RawClothingData.objects.get_or_create(
                        source=task.source,
                        source_id=item['source_id'],
                        defaults={
                            'task': task,
                            'source_url': item['source_url'],
                            'raw_data': item,
                        }
                    )
                    if created:
                        saved_count += 1
                except Exception as e:
                    crawler._log('warning', f'保存数据失败: {str(e)}', task=task)
            
            task.status = 'completed'
            task.items_saved = saved_count
            task.end_time = timezone.now()
            task.progress = 100
            task.save()
            
            crawler._log('info', f'采集任务完成，发现 {len(items)} 条，保存 {saved_count} 条', task=task)
            
            return {
                'success': True,
                'items_found': len(items),
                'items_saved': saved_count,
            }
            
        except Exception as e:
            task.status = 'failed'
            task.error_message = str(e)
            task.end_time = timezone.now()
            task.save()
            
            return {
                'success': False,
                'error': str(e),
            }

    @classmethod
    def create_ethnic_keywords(cls):
        ethnic_keywords = [
            ('汉族', '汉服,唐装,汉元素'),
            ('藏族', '藏袍,藏装,藏族服饰'),
            ('蒙古族', '蒙古袍,蒙古服饰,蒙族服装'),
            ('维吾尔族', '艾德莱斯,维吾尔族服饰,新疆服饰'),
            ('苗族', '苗服,苗族银饰,苗绣'),
            ('彝族', '彝族服饰,查尔瓦,彝族头帕'),
            ('壮族', '壮服,壮锦,壮族服饰'),
            ('满族', '旗装,旗袍,满族服饰'),
            ('朝鲜族', '韩服,朝鲜族服饰,朝鲜服'),
            ('回族', '回族服饰,礼拜服'),
            ('傣族', '傣服,傣族服饰,泼水节服饰'),
            ('白族', '白族服饰,大理服饰'),
            ('土家族', '土家族服饰,西兰卡普'),
            ('哈萨克族', '哈萨克族服饰,哈萨克族传统服饰'),
            ('黎族', '黎锦,黎族服饰'),
        ]
        return ethnic_keywords
