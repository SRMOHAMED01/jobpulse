# Scrapy settings for ingestion project

BOT_NAME = 'ingestion'

SPIDER_MODULES = ['ingestion.spiders']
NEWSPIDER_MODULE = 'ingestion.spiders'

USER_AGENT = 'JobPulseBot/1.0 (+https://github.com/SRMOHAMED01/jobpulse)'

ROBOTSTXT_OBEY = True

CONCURRENT_REQUESTS = 1
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 1.5
RANDOMIZE_DOWNLOAD_DELAY = True

COOKIES_ENABLED = False
TELNETCONSOLE_ENABLED = False

DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
}

ITEM_PIPELINES = {
    'ingestion.pipelines.CleanPipeline': 300,
    'ingestion.pipelines.ValidatePipeline': 400,
    'ingestion.pipelines.BronzePipeline': 500,
}

AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1
AUTOTHROTTLE_MAX_DELAY = 3
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
AUTOTHROTTLE_DEBUG = False

RETRY_ENABLED = True
RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 522, 524, 408, 429]
