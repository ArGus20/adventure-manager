from datetime import timedelta
from django.test import TestCase
from django.utils import timezone

from game_manager.forms import (
    AdventureCreateForm,
    AdventureNameSearchForm,
    UserUsernameSearchForm,
)
from game_manager.models import Adventure, AdventureSettings


class AdventureCreateFormTests(TestCase):
    def setUp(self):
        self.setting = AdventureSettings.objects.create(type="Fantasy")
        self.base_data = {
            "name": "Epic Quest",
            "description": "A journey to the unknown.",
            "difficulty": Adventure.Difficulty.LOW,
            "adventure_setting": self.setting.pk,
        }

    def test_form_valid_with_future_date(self):
        future_date = timezone.localdate() + timedelta(days=1)
        data = {**self.base_data, "start_date": future_date}
        form = AdventureCreateForm(data=data)

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["start_date"], future_date)

    def test_form_invalid_with_today_date(self):
        today = timezone.localdate()
        data = {**self.base_data, "start_date": today}
        form = AdventureCreateForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("start_date", form.errors)
        self.assertEqual(form.errors["start_date"], ["It must be future date!"])

    def test_form_invalid_with_past_date(self):
        past_date = timezone.localdate() - timedelta(days=1)
        data = {**self.base_data, "start_date": past_date}
        form = AdventureCreateForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("start_date", form.errors)
        self.assertEqual(form.errors["start_date"], ["It must be future date!"])

    def test_form_fields(self):
        form = AdventureCreateForm()
        expected_fields = [
            "name",
            "description",
            "start_date",
            "difficulty",
            "adventure_setting",
        ]
        self.assertEqual(list(form.fields.keys()), expected_fields)


class AdventureNameSearchFormTests(TestCase):
    def test_form_valid_with_data(self):
        form = AdventureNameSearchForm(data={"name": "Dragon"})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["name"], "Dragon")

    def test_form_valid_when_empty(self):
        form = AdventureNameSearchForm(data={})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["name"], "")

    def test_form_invalid_when_exceeds_max_length(self):
        long_name = "a" * 256
        form = AdventureNameSearchForm(data={"name": long_name})
        self.assertFalse(form.is_valid())
        self.assertIn("name", form.errors)

    def test_field_attributes(self):
        form = AdventureNameSearchForm()
        field = form.fields["name"]

        self.assertEqual(field.label, "")
        self.assertFalse(field.required)
        self.assertEqual(field.widget.attrs.get("placeholder"), "Search by name")


class UserUsernameSearchFormTests(TestCase):
    def test_form_valid_with_data(self):
        form = UserUsernameSearchForm(data={"username": "aragorn"})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["username"], "aragorn")

    def test_form_valid_when_empty(self):
        form = UserUsernameSearchForm(data={})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["username"], "")

    def test_form_invalid_when_exceeds_max_length(self):
        long_username = "u" * 256
        form = UserUsernameSearchForm(data={"username": long_username})
        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)

    def test_field_attributes(self):
        form = UserUsernameSearchForm()
        field = form.fields["username"]

        self.assertEqual(field.label, "")
        self.assertFalse(field.required)
        self.assertEqual(field.widget.attrs.get("placeholder"), "Search by username")
