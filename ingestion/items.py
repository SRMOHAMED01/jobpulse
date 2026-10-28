import scrapy


class JobItem(scrapy.Item):
    title = scrapy.Field()
    company_name = scrapy.Field()
    location = scrapy.Field()
    description = scrapy.Field()
    tags = scrapy.Field()
    salary = scrapy.Field()
    url = scrapy.Field()
    source = scrapy.Field()
    posted_at = scrapy.Field()
    collected_at = scrapy.Field()
    category = scrapy.Field()
