# SPDX-License-Identifier: AGPL-3.0-or-later
"""UI view tests (list, add, detail, edit, delete) against real DB rows (no mocks)."""

from __future__ import annotations

from importlib import import_module
from typing import Any

from netbox_services.orm import manager

from netbox_telephony.models import CarrierAccount, E911Address, Extension, PhoneNumber, SipTrunk

_django_test: Any = import_module("django.test")
_django_urls: Any = import_module("django.urls")
_TestCase: Any = _django_test.TestCase
_reverse: Any = _django_urls.reverse


class TelephonyViewsTest(_TestCase):
    user: Any
    objects: dict[str, Any]

    @classmethod
    def setUpTestData(cls) -> None:
        users_mod: Any = import_module("users.models")
        cls.user = users_mod.User.objects.create_superuser("telephony-viewer", "viewer@example.com", "pass")
        helpers: Any = import_module("netbox_telephony.tests.test_models")
        pbx = helpers.make_vm("pbx-view")
        account = helpers.make_account("view-account")
        trunk = manager(SipTrunk).create(account=account, username="view-trunk", pbx=pbx, auth="ip")
        address = manager(E911Address).create(
            name="view-address",
            full_name="Example Co",
            street_number="100",
            street_name="Main St",
            city="Edmonton",
            state="AB",
            postal_code="T5J 0A1",
            email="ops@example.com",
        )
        extension = manager(Extension).create(pbx=pbx, number="101", name="Front desk")
        number = manager(PhoneNumber).create(
            number="5555550101", account=account, trunk=trunk, e911_address=address, destination=extension
        )
        cls.objects = {
            "carrieraccount": account,
            "siptrunk": trunk,
            "e911address": address,
            "extension": extension,
            "phonenumber": number,
        }

    def test_detail_lists_the_model_fields(self) -> None:
        account = manager(CarrierAccount).get(name="view-account")
        resp = self.client.get(account.get_absolute_url())
        self.assertContains(resp, "view-account")
        self.assertContains(resp, "prod/x/external/voipms/a/api")

    def test_detail_shows_names_and_choice_labels(self) -> None:
        trunk = self.objects["siptrunk"]
        resp = self.client.get(trunk.get_absolute_url())
        for text in (
            "SIP Trunk",
            "Device Type",
            f"<td>{trunk.get_auth_display()}</td>",
            f"<td>{trunk.get_device_type_display()}</td>",
        ):
            with self.subTest(text=text):
                self.assertContains(resp, text)
        self.assertNotContains(resp, f"<td>{trunk.device_type}</td>")

    def test_detail_shows_ticks_and_initialisms(self) -> None:
        resp = self.client.get(self.objects["phonenumber"].get_absolute_url())
        self.assertContains(resp, "SMS")
        for text in ("<td>True</td>", "<td>False</td>"):
            self.assertNotContains(resp, text)

    def setUp(self) -> None:
        self.client.force_login(self.user)

    def test_all_crud_views_render(self) -> None:
        for name, obj in self.objects.items():
            for route, kwargs in (
                (f"plugins:netbox_telephony:{name}_list", {}),
                (f"plugins:netbox_telephony:{name}_add", {}),
                (f"plugins:netbox_telephony:{name}", {"pk": obj.pk}),
                (f"plugins:netbox_telephony:{name}_edit", {"pk": obj.pk}),
                (f"plugins:netbox_telephony:{name}_delete", {"pk": obj.pk}),
            ):
                with self.subTest(route=route):
                    resp = self.client.get(_reverse(route, kwargs=kwargs))
                    expected = (200, 302) if route.endswith("_delete") else (200,)
                    self.assertIn(resp.status_code, expected)
