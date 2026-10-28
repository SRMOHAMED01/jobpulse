import scrapy
from ingestion.items import JobItem


class JobicySpider(scrapy.Spider):
    name = "jobicy_spider"
    allowed_domains = ["jobicy.com"]
    start_urls = ["https://www.jobicy.com/api/v2/remote-jobs?count=50&tag=data%20engineer"]

    def parse(self, response):
        try:
            data = response.json()
            jobs = data.get("jobs", []) if isinstance(data, dict) else data
            for job in jobs:
                item = JobItem()
                item["title"] = job.get("jobTitle") or job.get("title")
                item["company_name"] = job.get("companyName") or job.get("company_name")
                item["location"] = job.get("jobGeo") or job.get("location") or "Remote"
                item["description"] = job.get("jobDescription") or job.get("description")
                item["tags"] = job.get("jobTags") or job.get("tags")
                item["salary"] = job.get("annualSalaryMin") or job.get("salary")
                item["url"] = job.get("url") or job.get("jobUrl")
                item["posted_at"] = job.get("pubDate") or job.get("posted_at")
                yield item
        except Exception as e:
            self.logger.error(f"Error parsing: {e}")
