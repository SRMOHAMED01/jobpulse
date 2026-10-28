"""Run Scrapy spiders for JobPulse ingestion."""
import sys
from pathlib import Path

from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from ingestion.spiders.remotive_spider import RemotiveSpider
from ingestion.spiders.jobicy_spider import JobicySpider


def run_all():
    process = CrawlerProcess(get_project_settings())
    process.crawl(RemotiveSpider)
    process.crawl(JobicySpider)
    process.start()


def run_remotive():
    process = CrawlerProcess(get_project_settings())
    process.crawl(RemotiveSpider)
    process.start()


def run_jobicy():
    process = CrawlerProcess(get_project_settings())
    process.crawl(JobicySpider)
    process.start()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        spider = sys.argv[1]
        if spider == "remotive":
            run_remotive()
        elif spider == "jobicy":
            run_jobicy()
        else:
            run_all()
    else:
        run_all()
