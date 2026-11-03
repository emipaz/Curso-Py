"""Araña didáctica que extrae citas y autores de Quotes to Scrape."""

import scrapy


class CitasSpider(scrapy.Spider):
    name = "citas"
    start_urls = ["https://quotes.toscrape.com/"]

    def parse(self, response):
        citas = response.css("div.quote")
        self.logger.info("Citas encontradas en esta página: %s", len(citas))

        for cita_actual in citas:
            yield {
                "cita": cita_actual.css("span.text::text").get(),
                "autor": cita_actual.css("small.author::text").get(),
            }

        siguiente = response.css("li.next a::attr(href)").get()
        self.logger.info("Siguiente página: %s", siguiente)
        if siguiente is not None:
            yield response.follow(siguiente, callback=self.parse)
