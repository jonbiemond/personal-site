AUTHOR = "Jonathan Biemond"
SITENAME = "Jonathan Biemond"
SITEURL = ""
SITE_DESCRIPTION = (
    "The personal website of Jonathan Biemond. A developer and data person."
)

PATH = "content"
PAGE_PATHS = ["pages"]
ARTICLE_PATHS = ["posts"]
TIMEZONE = "Europe/Zurich"

DEFAULT_LANG = "en"

# URL Settings
PAGE_URL = "{slug}.html"
PAGE_SAVE_AS = "{slug}.html"
ARTICLE_URL = "{category}/{slug}.html"
ARTICLE_SAVE_AS = "{category}/{slug}.html"
CATEGORY_URL = "{slug}/"
CATEGORY_SAVE_AS = "{slug}.html"
TAG_URL = "tag/{slug}/"
TAG_SAVE_AS = "tag/{slug}.html"

# Markdown processor
MARKDOWN = {
    "extension_configs": {
        "markdown.extensions.codehilite": {"css_class": "highlight"},
        "markdown.extensions.extra": {},
        "markdown.extensions.meta": {},
        "markdown.extensions.toc": {
            "anchorlink": True,
            "anchorlink_class": "anchorlink",
        },
        "pymdownx.quotes": {
            "callouts": True,
        },
    },
    "output_format": "html5",
}

# Feed generation is usually not desired when developing
FEED_ALL_ATOM = None
CATEGORY_FEED_ATOM = None
TRANSLATION_FEED_ATOM = None
AUTHOR_FEED_ATOM = None
AUTHOR_FEED_RSS = None

# Blogroll
LINKS = ()

# Social widget
SOCIAL = ()

DEFAULT_PAGINATION = False

STATIC_PATHS = [
    "extra",
    "pdfs",
]

EXTRA_PATH_METADATA = {
    "extra/robots.txt": {"path": "robots.txt"},
    "extra/favicon.ico": {"path": "favicon.ico"},
    "pdfs/biemond_jonathan_resume.pdf": {"path": "biemond_jonathan_resume.pdf"},
}
