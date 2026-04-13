from telegram.ext import Application

from .config import *

from pymongo import MongoClient
import logging

import dns.resolver

dns.resolver.default_resolver=dns.resolver.Resolver(configure=False)
dns.resolver.default_resolver.nameservers=['8.8.8.8']

app = Application.builder().token(TOKEN).build()

client = MongoClient(MONGO_URI)

db = client['kanjiupload']
kanji_collection = db.get_collection('kanji')
user_collection = db.get_collection('users')

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler('log.txt'),
              logging.StreamHandler()],
    level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)

LOGGER = logging.getLogger(__name__)
