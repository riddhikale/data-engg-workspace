import json
import re
import urllib.error
import urllib.request

import duckdb


API_URL = (
    "https://api.github.com/repos/"
    "DataTalksClub/data-engineering-zoomcamp/issues"
)

DATABASE_PATH = "taxi_rides.duckdb"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "data-engg-workspace",
}

TIMEOUT = 30
PER_PAGE = 100