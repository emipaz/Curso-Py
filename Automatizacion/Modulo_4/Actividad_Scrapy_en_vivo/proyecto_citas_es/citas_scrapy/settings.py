"""Configuración del proyecto didáctico de Scrapy."""

BOT_NAME = "citas_scrapy"

SPIDER_MODULES = ["citas_scrapy.spiders"]
NEWSPIDER_MODULE = "citas_scrapy.spiders"

ROBOTSTXT_OBEY = True

DOWNLOAD_DELAY = 1
CONCURRENT_REQUESTS_PER_DOMAIN = 1

AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0

FEED_EXPORT_ENCODING = "utf-8"
