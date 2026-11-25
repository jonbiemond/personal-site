Title: Django: automatically display timestamps in a user's time zone
Date: 2026-12-03 12:47
Tags: Django
Slug: django-user-time-zone
Author: Jonathan Biemond
Summary: Automatically get a user's time zone from their browser and use it to display timestamps in the local time.

To display a timestamp in a user's local time with Django all you need is their time zone.
Easily grab it from the browser using JavaScript and store it in a cookie.
Add this script to the end of your `<body>` tag in `base.html`.
```html
<body>
  ...
  <script>
    const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    document.cookie = "timezone=" + timezone;
  </script>
</body>
```

Then create a new middleware to read the time zone from the cookie and activate it for every request.
Add the middleware to your main app in a file called `middleware.py`:
```python
import zoneinfo

from django.utils import timezone


class TimezoneMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        """Read the time zone from cookies and activate it for the response."""
        tzname = request.COOKIES.get("timezone")
        # timezone.activate applies to the thread
        # deactivate to use the default time zone
        if tzname is not None:
            timezone.activate(zoneinfo.ZoneInfo(tzname))
        else:
            timezone.deactivate()
        return self.get_response(request)
```

Finally, add the middleware to your `settings.py`:
```python
MIDDLEWARE = [
    ...,
    "your_app.middleware.TimezoneMiddleware",
]
```

Any time zone aware timestamps should now render in the user's local time!

## Troubleshooting
Still not working? Below are some possible causes.
It's also worth reading through [Django's documentation on time zones](https://docs.djangoproject.com/en/dev/topics/i18n/timezones/).

### Browser Availability
The `Intl.DateTimeFormat` object is somewhat new, but widely available in browsers since 2017.
[https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/DateTimeFormat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/DateTimeFormat)

### Enable Time Zone Support
Time zone support is enabled by default in Django.
Double check `USE_TZ = True` in your `settings.py` file.

### Time Zone Aware Timestamps
The timestamps must be time-zone-aware for Django to convert them.
If you create a timestamp in your code this way, it's wrong!
```python
import datetime

now = datetime.datetime.now()
```

Replace with this instead:
```python
from django.utils import timezone

now = timezone.now()
```

### Timestamps in the Database
Timestamps returned from the database in a `DateTimeField` are assumed to be in the same time zone as the `TIME_ZONE` setting.
Make sure all timestamps saved to the database are time-zone-aware.
If a timestamp is saved to the database without a time zone, it will not be saved as is.
This will lead to discrepancies when the system time zone does not match the `TIME_ZONE` setting.
