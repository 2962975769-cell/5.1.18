import os
import sys
from datetime import datetime, timedelta
from decimal import Decimal
from django.conf import settings
from django.utils import timezone

try:
    import findspark
    findspark.init()
    from pyspark.sql import SparkSession
    from pyspark.sql.functions import col, avg, max, min, count, sum, when, lit, round, percentile_approx, collect_list
    from pyspark.sql.types import StructType, StructField, StringType, DecimalType, IntegerType, DoubleType, TimestampType, ArrayType
    SPARK_AVAILABLE = True
except ImportError:
    SPARK_AVAILABLE = False

class SparkDataProcessor:
    def __init__(self):
        self.spark = None
        if SPARK_AVAILABLE:
            self._init_spark()

    def _init_spark(self):
        if not SPARK_AVAILABLE:
            return
        
        spark_config = getattr(settings, 'SPARK_CONFIG', {
            'app_name': 'EthnicClothingAnalytics',
            'master': 'local[*]',
        })
        
        self.spark = SparkSession.builder \
            .appName(spark_config.get('app_name', 'EthnicClothingAnalytics')) \
            .master(spark_config.get('master', 'local[*]')) \
            .config("spark.driver.memory", "2g") \
            .config("spark.executor.memory", "2g") \
            .getOrCreate()

    def stop(self):
        if self.spark:
            self.spark.stop()

    def process_raw_data(self, raw_data_list):
        if not SPARK_AVAILABLE:
            return self._simple_process_raw_data(raw_data_list)
        
        schema = StructType([
            StructField('source_id', StringType(), True),
            StructField('source_url', StringType(), True),
            StructField('name', StringType(), True),
            StructField('description', StringType(), True),
            StructField('price', DecimalType(10, 2), True),
            StructField('original_price', DecimalType(10, 2), True),
            StructField('ethnic_group', StringType(), True),
            StructField('region', StringType(), True),
            StructField('sales_count', IntegerType(), True),
            StructField('rating', DoubleType(), True),
            StructField('review_count', IntegerType(), True),
            StructField('material', StringType(), True),
            StructField('colors', StringType(), True),
            StructField('sizes', StringType(), True),
            StructField('source', StringType(), True),
            StructField('crawl_date', StringType(), True),
        ])
        
        df = self.spark.createDataFrame(raw_data_list, schema)
        
        cleaned_df = df \
            .withColumn('price_clean', when(col('price').isNull(), lit(0)).otherwise(col('price'))) \
            .withColumn('sales_count_clean', when(col('sales_count').isNull(), lit(0)).otherwise(col('sales_count'))) \
            .withColumn('rating_clean', when(col('rating').isNull(), lit(0)).otherwise(col('rating')))
        
        return cleaned_df.collect()

    def _simple_process_raw_data(self, raw_data_list):
        processed = []
        for item in raw_data_list:
            processed_item = item.copy()
            processed_item['price_clean'] = item.get('price', 0) or 0
            processed_item['sales_count_clean'] = item.get('sales_count', 0) or 0
            processed_item['rating_clean'] = item.get('rating', 0) or 0
            processed.append(processed_item)
        return processed

    def analyze_price_distribution(self, clothing_items, ethnic_group=None):
        if not clothing_items:
            return {}
        
        if SPARK_AVAILABLE:
            return self._spark_price_analysis(clothing_items, ethnic_group)
        else:
            return self._simple_price_analysis(clothing_items, ethnic_group)

    def _spark_price_analysis(self, clothing_items, ethnic_group=None):
        data = []
        for item in clothing_items:
            data.append({
                'price': float(item.price),
                'ethnic_group': item.ethnic_group.name if item.ethnic_group else '未知',
                'sales_count': item.sales_count,
                'region': item.region or '未知',
            })
        
        schema = StructType([
            StructField('price', DoubleType(), True),
            StructField('ethnic_group', StringType(), True),
            StructField('sales_count', IntegerType(), True),
            StructField('region', StringType(), True),
        ])
        
        df = self.spark.createDataFrame(data, schema)
        
        if ethnic_group:
            df = df.filter(col('ethnic_group') == ethnic_group)
        
        price_ranges = [
            (0, 100, '0-100元'),
            (100, 300, '100-300元'),
            (300, 500, '300-500元'),
            (500, 1000, '500-1000元'),
            (1000, 2000, '1000-2000元'),
            (2000, 5000, '2000-5000元'),
            (5000, float('inf'), '5000元以上'),
        ]
        
        result = {}
        for low, high, label in price_ranges:
            if high == float('inf'):
                count = df.filter(col('price') >= low).count()
            else:
                count = df.filter((col('price') >= low) & (col('price') < high)).count()
            result[label] = count
        
        stats = df.agg(
            round(avg('price'), 2).alias('avg_price'),
            min('price').alias('min_price'),
            max('price').alias('max_price'),
            round(percentile_approx('price', 0.5), 2).alias('median_price'),
            count('*').alias('total_count')
        ).collect()[0]
        
        return {
            'price_distribution': result,
            'statistics': {
                'avg_price': float(stats['avg_price']),
                'min_price': float(stats['min_price']),
                'max_price': float(stats['max_price']),
                'median_price': float(stats['median_price']),
                'total_count': int(stats['total_count'])
            }
        }

    def _simple_price_analysis(self, clothing_items, ethnic_group=None):
        prices = []
        for item in clothing_items:
            if ethnic_group and item.ethnic_group and item.ethnic_group.name != ethnic_group:
                continue
            if item.price > 0:
                prices.append(float(item.price))
        
        if not prices:
            return {'price_distribution': {}, 'statistics': {}}
        
        price_ranges = {
            '0-100元': 0,
            '100-300元': 0,
            '300-500元': 0,
            '500-1000元': 0,
            '1000-2000元': 0,
            '2000-5000元': 0,
            '5000元以上': 0,
        }
        
        for price in prices:
            if price < 100:
                price_ranges['0-100元'] += 1
            elif price < 300:
                price_ranges['100-300元'] += 1
            elif price < 500:
                price_ranges['300-500元'] += 1
            elif price < 1000:
                price_ranges['500-1000元'] += 1
            elif price < 2000:
                price_ranges['1000-2000元'] += 1
            elif price < 5000:
                price_ranges['2000-5000元'] += 1
            else:
                price_ranges['5000元以上'] += 1
        
        prices_sorted = sorted(prices)
        n = len(prices_sorted)
        
        return {
            'price_distribution': price_ranges,
            'statistics': {
                'avg_price': round(sum(prices) / n, 2),
                'min_price': prices_sorted[0],
                'max_price': prices_sorted[-1],
                'median_price': prices_sorted[n // 2] if n % 2 == 1 else (prices_sorted[n//2 - 1] + prices_sorted[n//2]) / 2,
                'total_count': n
            }
        }

    def analyze_region_sales(self, clothing_items):
        if not clothing_items:
            return []
        
        region_data = {}
        for item in clothing_items:
            region = item.region or '未知'
            if region not in region_data:
                region_data[region] = {
                    'region': region,
                    'total_sales': 0,
                    'total_revenue': 0,
                    'item_count': 0,
                    'prices': []
                }
            region_data[region]['total_sales'] += item.sales_count
            region_data[region]['total_revenue'] += float(item.price) * item.sales_count
            region_data[region]['item_count'] += 1
            region_data[region]['prices'].append(float(item.price))
        
        result = []
        for data in region_data.values():
            avg_price = sum(data['prices']) / len(data['prices']) if data['prices'] else 0
            result.append({
                'region': data['region'],
                'total_sales': data['total_sales'],
                'total_revenue': round(data['total_revenue'], 2),
                'item_count': data['item_count'],
                'avg_price': round(avg_price, 2)
            })
        
        return sorted(result, key=lambda x: x['total_sales'], reverse=True)

    def analyze_ethnic_classification(self, clothing_items):
        if not clothing_items:
            return []
        
        ethnic_data = {}
        for item in clothing_items:
            if not item.ethnic_group:
                continue
            
            ethnic_name = item.ethnic_group.name
            if ethnic_name not in ethnic_data:
                ethnic_data[ethnic_name] = {
                    'ethnic_group': ethnic_name,
                    'ethnic_obj': item.ethnic_group,
                    'total_items': 0,
                    'total_sales': 0,
                    'prices': [],
                    'categories': {},
                    'regions': {}
                }
            
            ethnic_data[ethnic_name]['total_items'] += 1
            ethnic_data[ethnic_name]['total_sales'] += item.sales_count
            ethnic_data[ethnic_name]['prices'].append(float(item.price))
            
            if item.category:
                cat_name = item.category.name
                ethnic_data[ethnic_name]['categories'][cat_name] = ethnic_data[ethnic_name]['categories'].get(cat_name, 0) + 1
            
            region = item.region or '未知'
            ethnic_data[ethnic_name]['regions'][region] = ethnic_data[ethnic_name]['regions'].get(region, 0) + 1
        
        result = []
        for data in ethnic_data.values():
            avg_price = sum(data['prices']) / len(data['prices']) if data['prices'] else 0
            
            top_categories = sorted(data['categories'].items(), key=lambda x: x[1], reverse=True)[:5]
            top_regions = sorted(data['regions'].items(), key=lambda x: x[1], reverse=True)[:5]
            
            result.append({
                'ethnic_group': data['ethnic_obj'],
                'total_items': data['total_items'],
                'total_sales': data['total_sales'],
                'avg_price': round(avg_price, 2),
                'top_categories': [{'name': c[0], 'count': c[1]} for c in top_categories],
                'top_regions': [{'name': r[0], 'count': r[1]} for r in top_regions],
            })
        
        return sorted(result, key=lambda x: x['total_items'], reverse=True)
