import scrapy
from scrapy import Spider
from scrapy.http.response.html import HtmlResponse
from books.items import BooksItem, InformationItem, DescriptionItem


class BookscrawlerSpider(Spider):
    name = "bookscrawler"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com"]

    def parse(self, response: HtmlResponse):

        links = response.xpath("//article[@class = 'product_pod']//a/@href").getall()
        for link in links:
            book_item = BooksItem()
            yield response.follow(url=link,
                                callback=self.parse_info,
                                meta={"book_item": book_item})
        
        next_page_link = response.xpath("//li[@class = 'next']/a/@href").get()
        if next_page_link:
            yield response.follow(url=next_page_link, callback=self.parse)
    
    def parse_info(self, response: HtmlResponse):

        book_item = response.meta["book_item"]
        image_link = response.xpath("//div[@class = 'item active']/img/@src").get()
        adaptor = {
            "Zero": 0,
            "One": 1,
            "Two": 2,
            "Three": 3,
            "Four": 4,
            "Five": 5
        }
        description_item = DescriptionItem()
        information_item = InformationItem()

        rating = response.xpath("//div[contains(@class, 'product_main')]/p[3]/@class").get().split()[1] 
        description_item["title"] = response.xpath("//div[contains(@class, 'product_main')]/h1/text()").get()
        description_item["price"] = response.xpath("//div[contains(@class, 'product_main')]/p[1]/text()").get()
        description_item["status"] = response.xpath("normalize-space(//div[contains(@class, 'product_main')]/p[2])").get()
        description_item["rating"] = adaptor[rating]
        description_item["description"] = response.xpath("//article/p/text()").get()
        
        information_item["upc"] = response.xpath("//table[contains(@class, 'table-striped')]//tr[1]/td/text()").get()
        information_item["prod_type"] = response.xpath("//table[contains(@class, 'table-striped')]//tr[2]/td/text()").get() 
        information_item["price_excl_tax"] = response.xpath("//table[contains(@class, 'table-striped')]//tr[3]/td/text()").get()
        information_item["price_incl_tax"] = response.xpath("//table[contains(@class, 'table-striped')]//tr[4]/td/text()").get() 
        information_item["tax"] = response.xpath("//table[contains(@class, 'table-striped')]//tr[5]/td/text()").get()
        information_item["avail_in_stock"] = response.xpath("//table[contains(@class, 'table-striped')]//tr[6]/td/text()").get()
        information_item["num_of_reviews"] = int(response.xpath("//table[contains(@class, 'table-striped')]//tr[7]/td/text()").get())

        book_item["description"] = description_item
        book_item["information"] = information_item

        yield response.follow(url=image_link,
                              callback=self.parse_image,
                              meta={"book_item": book_item})
    
    def parse_image(self, response: HtmlResponse):

        book_item = response.meta["book_item"]
        book_item["image"] = response.body

        yield book_item