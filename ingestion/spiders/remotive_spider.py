import scrapy
from ingestion.items import JobItem


class RemotiveSpider(scrapy.Spider):
    name = "remotive_spider"
    allowed_domains = ["remotive.com"]
    start_urls = ["https://remotive.com/api/remote-jobs?category=data"]

    def parse(self, response):
        try:
            data = response.json()
            jobs = data.get("jobs", []) if isinstance(data, dict) else data
            for job in jobs:
                item = JobItem()
                item["title"] = job.get("title")
                item["company_name"] = job.get("company_name")
                item["location"] = job.get("candidate_required_location") or job.get("location")
                item["description"] = job.get("description")
                item["tags"] = job.get("tags")
                item["salary"] = job.get("salary")
                item["url"] = job.get("url")
                item["posted_at"] = job.get("publication_date")
                item["category"] = job.get("category")
                yield item
        except Exception as e:
            self.logger.error(f"Error parsing: {e}")
