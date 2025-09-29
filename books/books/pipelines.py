# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
from scrapy import Spider
from books.items import BooksItem, InformationItem, DescriptionItem, ImageItem
import re
import os
import json
from typing import List

class BooksPipeline:

    list_images: List[ImageItem] = []
    list_information: List[InformationItem] = []
    list_description: List[DescriptionItem] = []
    batch_size = 0
    batch_count = 0
    count = 0
    images_home = None
    jsons_home = None
    information_home = None
    description_home = None

    def open_spider(self, spider: Spider): 

        information_folder = spider.settings.get("INFORMATION_FOLDER")
        description_folder = spider.settings.get("DESCRIPTION_FOLDER")

        self.images_home = spider.settings.get("IMAGES_HOME")
        self.jsons_home = spider.settings.get("JSONS_HOME")
        self.batch_size = spider.settings.get("BATCH_SIZE")
        self.information_home = os.path.join(self.jsons_home, information_folder)
        self.description_home = os.path.join(self.jsons_home, description_folder)
        

    def process_item(self, item: BooksItem, spider: Spider):

        image_item = ImageItem()
        image_name = item["description"]["title"]
        image_content = item["image"]
        image_item["name"] = image_name
        image_item["image"] = image_content

        description_item = item["description"]
        information_item = item["information"]

        self.count += 1
        self.list_images.append(image_item)
        self.list_description.append(description_item)
        self.list_information.append(information_item)

        if self.count == self.batch_size:
            self.save_data()
        
        return item
    
    def close_spider(self, spider: Spider):

        if self.count > 0:
            self.save_data()

    def save_jsons_description(self):
        description_path = self.generate_json_description_data_path()
        with open(description_path, mode="w") as file:
            file.write("[\n")
            for description in self.list_description:
                file.write(json.dumps(dict(description))+",\n") 
            file.seek(file.tell()-3) 
            file.truncate() 
            file.write("\n]")
    
    def save_jsons_information(self):
        information_path = self.generate_json_information_data_path()
        with open(information_path, mode="w") as file:
            file.write("[\n")
            for information in self.list_information:
                file.write(json.dumps(dict(information))+",\n") 
            file.seek(file.tell()-3) 
            file.truncate() 
            file.write("\n]")

    def save_images_file(self):
        for image in self.list_images:
            image_path = self.generate_image_path(image["name"])
            with open(image_path, mode="wb") as file:
                file.write(image["image"])
    

    def generate_json_description_data_path(self) -> str:
        text = f"description-data-batch-{self.batch_count}.json"
        text = os.path.join(self.description_home, text)
        return text
    
    def generate_json_information_data_path(self) -> str:
        text = f"information-data-batch-{self.batch_count}.json"
        text = os.path.join(self.information_home, text)
        return text
    
    def generate_image_path(self ,text: str, extension: str = ".jpg") -> str:
        if not text:
            return "untitled" + extension

        text = str(text)
        text = re.sub(r'[^a-zA-Z0-9\s_-]', '', text)
        text = re.sub(r'\s+', '-', text.strip())
        text = text.lower() + extension
        text = os.path.join(self.images_home, text)
        return text

    def clear_all_list(self):
        self.list_description.clear()
        self.list_information.clear()
        self.list_images.clear()
    
    def save_data(self):
        self.batch_count += 1
        self.save_images_file()
        self.save_jsons_description()
        self.save_jsons_information()
        self.clear_all_list()
        self.count = 0