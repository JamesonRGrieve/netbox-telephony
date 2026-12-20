# SPDX-License-Identifier: AGPL-3.0-or-later
"""REST CRUD against a real DB and the real API client (no mocks)."""

from __future__ import annotations

import unittest
from typing import TYPE_CHECKING, Any, ClassVar

from tenancy.models import Tenant
from utilities.testing import APIViewTestCases

from netbox_telephony.choices import CarrierChoices, TrunkAuthChoices
from netbox_telephony.models import CarrierAccount, E911Address, Extension, PhoneNumber, SipTrunk

from .test_models import make_vm

if TYPE_CHECKING:
    from django.db.models import Model


class _Namespace:
    view_namespace: ClassVar[str] = "plugins-api:netbox_telephony"


class _CRUD(
    _Namespace,
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    APIViewTestCases.DeleteObjectViewTestCase,
):
    """Shared CRUD bases. A TestCase subclass with no model would itself be collected, so skip it."""

    @classmethod
    def setUpClass(cls) -> None:
        if cls is _CRUD:
            raise unittest.SkipTest("abstract API test base")
        super().setUpClass()


class CarrierAccountAPITest(_CRUD):
    create_data: ClassVar[list[dict[str, Any]]]

    model: type[Model] = CarrierAccount
    brief_fields: ClassVar[Any] = ["carrier", "display", "id", "name", "url"]
    bulk_update_data: ClassVar[Any] = {"description": "updated"}

    @classmethod
    def setUpTestData(cls) -> None:
        for i in range(3):
            CarrierAccount.objects.create(name=f"acct{i}", carrier=CarrierChoices.VOIPMS)
        cls.create_data = [{"name": f"new{i}", "carrier": CarrierChoices.VOIPMS} for i in range(3)]


class SipTrunkAPITest(_CRUD):
    create_data: ClassVar[list[dict[str, Any]]]

    model: type[Model] = SipTrunk
    brief_fields: ClassVar[Any] = ["account", "display", "id", "url", "username"]
    bulk_update_data: ClassVar[Any] = {"description": "updated"}

    @classmethod
    def setUpTestData(cls) -> None:
        acct = CarrierAccount.objects.create(name="acct", carrier=CarrierChoices.VOIPMS)
        pbx = make_vm("pbx")
        for i in range(3):
            SipTrunk.objects.create(account=acct, username=f"t{i}", pbx=pbx, auth=TrunkAuthChoices.IP)
        cls.create_data = [
            {"account": acct.pk, "username": f"new{i}", "auth": TrunkAuthChoices.IP, "pbx": pbx.pk} for i in range(3)
        ]


class E911AddressAPITest(_CRUD):
    create_data: ClassVar[list[dict[str, Any]]]

    model: type[Model] = E911Address
    brief_fields: ClassVar[Any] = ["display", "full_name", "id", "name", "url"]
    bulk_update_data: ClassVar[Any] = {"other_info": "updated"}

    @classmethod
    def _addr(cls, name: str) -> dict[str, str]:
        return {
            "name": name,
            "full_name": "Example Co",
            "street_number": "100",
            "street_name": "Main St",
            "city": "Edmonton",
            "state": "AB",
            "postal_code": "T5J 0A1",
            "email": "ops@example.com",
        }

    @classmethod
    def setUpTestData(cls) -> None:
        for i in range(3):
            E911Address.objects.create(**cls._addr(f"a{i}"))
        cls.create_data = [cls._addr(f"new{i}") for i in range(3)]


class ExtensionAPITest(_CRUD):
    create_data: ClassVar[list[dict[str, Any]]]

    model: type[Model] = Extension
    brief_fields: ClassVar[Any] = ["display", "id", "number", "pbx", "url"]
    bulk_update_data: ClassVar[Any] = {"description": "updated"}

    @classmethod
    def setUpTestData(cls) -> None:
        pbx = make_vm("pbx")
        for i in range(3):
            Extension.objects.create(pbx=pbx, number=f"10{i}", name=f"e{i}")
        cls.create_data = [{"pbx": pbx.pk, "number": f"20{i}", "name": f"n{i}"} for i in range(3)]


class PhoneNumberAPITest(_CRUD):
    create_data: ClassVar[list[dict[str, Any]]]

    model: type[Model] = PhoneNumber
    brief_fields: ClassVar[Any] = ["account", "display", "id", "number", "url"]
    bulk_update_data: ClassVar[Any] = {"description": "updated"}

    @classmethod
    def setUpTestData(cls) -> None:
        acct = CarrierAccount.objects.create(name="acct", carrier=CarrierChoices.VOIPMS)
        biz = Tenant.objects.create(name="Example Co", slug="example-co")
        for i in range(3):
            PhoneNumber.objects.create(number=f"555555010{i}", account=acct, tenant=biz)
        cls.create_data = [{"number": f"555555020{i}", "account": acct.pk, "tenant": biz.pk} for i in range(3)]
