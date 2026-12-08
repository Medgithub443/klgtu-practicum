SEED = 42

DATA_DIR = "data"
LOGS_DIR = "logs"
OUTPUT_DIR = "output"
LOG_FILE = "app.log"

Z_SCORE_THRESHOLD = 3.0
IQR_FACTOR = 1.5

CSV_FILES = [
    "HR_dataset.csv",
    "IMDB_dataset.csv",
    "automobile_dataset.csv",
    "customer_dataset.csv",
    "jobs_dataset.csv",
    "sales_dataset.csv",
]

NA_TOKENS = {"", "nan", "na", "n/a", "null", "none", "-", "#n/a", "#na"}

DATE_PATTERNS = [
    "%Y-%m-%d",
    "%m/%d/%Y",
    "%d/%m/%Y",
    "%Y/%m/%d",
    "%B %d, %Y",
    "%b %d, %Y",
    "%m-%d-%Y",
    "%d %m %Y",
    "%Y.%m.%d",
    "%d.%m.%Y",
    "%Y %m %d",
    "%m %d %Y",
]
