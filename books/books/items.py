# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class BooksItem(scrapy.Item):

    image = scrapy.Field()
    description = scrapy.Field()
    information = scrapy.Field()

class DescriptionItem(scrapy.Item):

    title = scrapy.Field()
    price = scrapy.Field()
    status = scrapy.Field()
    rating = scrapy.Field()
    description = scrapy.Field()

class InformationItem(scrapy.Item):

    upc = scrapy.Field()
    prod_type = scrapy.Field()
    price_excl_tax = scrapy.Field()
    price_incl_tax = scrapy.Field()
    tax = scrapy.Field()
    avail_in_stock = scrapy.Field()
    num_of_reviews = scrapy.Field()

class ImageItem(scrapy.Item):
    name = scrapy.Field()
    image = scrapy.Field()