Title: Django: write email tests with pytest
Date: 2026-12-29 12:48
Tags: Django Testing Pytest
Slug: django-pytest-email
Author: Jonathan Biemond
Summary: Write tests for Django's built-in email features using Pytest.

When learning a new framework feature, writing tests can be the hardest part.
At the same time, it is very valuable to have tests at the beginning.
Automated tests provide quick and precise feedback, speeding up the process of learning
and understanding.

Django has the [functionality to send emails](https://docs.djangoproject.com/en/stable/topics/email/)
right out of the box.
It even provides utilities to simplify testing.
We'll use the classic contact form example and pytest as the testing framework.
If you're using Django's included test framework look at the
[test example in the docs](https://docs.djangoproject.com/en/stable/topics/testing/tools/#email-services).

## Test an email is sent
Suppose we would to like ensure an email is sent when `.send_email()` is called on a `ContactForm`.

```python
from app.forms import ContactForm


def test_contact_form_send_email(mailoutbox):
    """An email is sent and contains the user's message."""
    data = {
        "name": "Fred Astaire",
        "email": "fred@astaire.com",
        "message": "Either the camera will dance, or I will.",
    }
    form = ContactForm(data=data)
    assert form.is_valid(), dict(form.errors)

    emails_sent = form.send_email()
    assert emails_sent == 1
    assert len(mailoutbox) == 1

    email = mailoutbox[0]
    assert email.subject == "Contact Request - Fred Astaire"
    assert email.body_contains(data["message"]), email.body
```

We pass data into the form, check that it is valid and call `.send_email()` to send the email.
To inspect sent messages we have the [`mailoutbox` pytest-django fixture](https://pytest-django.readthedocs.io/en/stable/helpers.html#mailoutbox).
It stores a list of all emails that were sent during the test.

We also verify the content.
[`EmailMultiAlternatives.body_contains()`](https://docs.djangoproject.com/en/stable/topics/email/#django.core.mail.EmailMultiAlternatives.body_contains)
checks all alternatives for the text, so prefer it to `assert message in email.body`.
Appending `, email.body` to the assert statement includes the body in the failure output.


> [!NOTE]
> No emails are actually sent when running tests.
> Django automatically patches the email `BACKEND` with an in-memory backend.
> Read more about it in [Django's testing documentation](https://docs.djangoproject.com/en/stable/topics/testing/tools#email-services).

## Implementation
Now for the form code that sends the email in `app/forms.py`.

```python
from django import forms
from django.core import mail


class ContactForm(forms.Form):
    name = forms.CharField()
    email = forms.EmailField(widget=forms.Textarea)
    message = forms.TextField()

    def send_email(self):
        return mail.send_mail(
            subject=f"Contact Request - {self.cleaned_data['name']}",
            message=self.cleaned_data["message"],
            from_email="noreply@yourapp.com",
            recipient_list=["admin@yourapp.com"],
        )
```

Tests are green.

## Other email attributes to test
An `EmailMessage` has a handful of other attributes you may want to check for.
In practice, I would have a separate function to build the message
with new tests isolated from any form behaviour.

```python
def test_contact_form_send_email(mailoutbox):
    ...
    email = mailoutbox[0]
    assert email.from_email == "noreply@yourapp.com"
    assert "admin@yourapp.com" in email.to
    # Mailer backend used
    assert email.sent_using == "default"
    # HTML alternative exists
    assert email.alternatives[0].mimetype == "text/html"
```

## Testing on-commit callbacks
When saving data to the database and then sending an email, you likely only want to trigger
the email if the data is saved successfully.
[Django provides an `on_commit` function](https://docs.djangoproject.com/en/stable/topics/db/transactions/#django.db.transaction.on_commit)
for exactly this scenario.
Adjust the test slightly to call the form's `.save()` method instead.

```python
from app.forms import ContactForm


def test_contact_form_save_sends_an_email(
    mailoutbox, django_capture_on_commit_callbacks
):
    """An email is sent when the form is saved and the transaction commits."""
    data = {
        "name": "Fred Astaire",
        "email": "fred@astaire.com",
        "message": "Either the camera will dance, or I will.",
    }
    form = ContactForm(data=data)
    assert form.is_valid(), dict(form.errors)

    with django_capture_on_commit_callbacks(execute=True) as callbacks:
        form.save()

    assert len(callbacks) == 1
    assert len(mailoutbox) == 1

    email = mailoutbox[0]
    assert email.subject == "Contact Request - Fred Astaire"
    assert email.body_contains(data["message"]), email.body
```

Because tests themselves run in transactions, we need to explicitly execute the callback.
So we use another [pytest-django fixture, `django_capture_on_commit_callbacks`](https://pytest-django.readthedocs.io/en/stable/helpers.html#django-capture-on-commit-callbacks).
This gives us a list of the executed callbacks to verify.

And here's an example of the form implementation using `on_commit`.
It may also be used as a decorator if you wish to inline `._send_email()` into `.save()`.

```python
from django import forms
from django.core import mail
from django.db import transaction

from apps.models import ContactRequest


class ContactForm(forms.ModelForm):
    name = forms.CharField()
    email = forms.EmailField(wiget=forms.Textarea)
    message = forms.TextField()

    class Meta:
        model = ContactRequest
        fields = ("name", "email", "message")

    def save(self, commit=True):
        instance = super().save(commit=commit)
        transaction.on_commit(self._send_email)
        return instance

    def _send_email(self):
        return mail.send_mail(
            subject=f"Contact Request - {self.cleaned_data['name']}",
            message=self.cleaned_data["message"],
            from_email="noreply@yourapp.com",
            recipient_list=["admin@yourapp.com"],
        )
```

## Next steps
In production you'll send your email via a mail server.
There are many good options, with most external services requiring payment.
Then in Django you'll configure an
[email backend](https://docs.djangoproject.com/en/stable/topics/email/#email-backends)
using the credentials of your provider.

> [!TIP]
> For very basic needs, I like [Cloudflare's free email service](https://developers.cloudflare.com/email-service/get-started/send-emails/).
> It lets you send emails to a preauthorized list of recipients.

You have likely noticed that your submit requests are much slower now that they
are also sending an email. Consider sending the email in the background using
[Django's Tasks Framework](https://docs.djangoproject.com/en/stable/topics/tasks/).

If you send more than a trivial amount of emails,
a Mail Transfer Agent (MTA) is quite useful.
An MTA can handle things like queuing email and retries for delivery failures.
Ken Whitesell [lists more reasons](https://forum.djangoproject.com/t/deprecating-or-changing-how-django-core-mail-handles-fail-silently/44278/11) on the Django Forum.
[Postfix](https://www.postfix.org/) is a popular choice for MTA.
