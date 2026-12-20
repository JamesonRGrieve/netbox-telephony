# SPDX-License-Identifier: AGPL-3.0-or-later
"""Model validation against a real test database (no mocks)."""

from __future__ import annotations

from typing import Any

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from tenancy.models import Tenant
from virtualization.models import Cluster, ClusterType, VirtualMachine

from netbox_telephony.choices import CarrierChoices, TrunkAuthChoices
from netbox_telephony.filtersets import PhoneNumberFilterSet
from netbox_telephony.models import (
    CarrierAccount,
    E911Address,
    Extension,
    PhoneNumber,
    SipTrunk,
    validate_codecs,
    validate_extension,
    validate_number,
    validate_openbao_ref,
)


def make_vm(name: str) -> VirtualMachine:
    ctype = ClusterType.objects.get_or_create(name="PVE", slug="pve")[0]
    cluster = Cluster.objects.get_or_create(name="node", type=ctype)[0]
    return VirtualMachine.objects.create(name=name, cluster=cluster)


def make_account(name: str = "main") -> CarrierAccount:
    return CarrierAccount.objects.create(
        name=name, carrier=CarrierChoices.VOIPMS, api_ref="prod/x/external/voipms/a/api"
    )


class ValidatorTest(TestCase):
    def test_openbao_ref(self) -> None:
        validate_openbao_ref("")
        validate_openbao_ref("prod/example/external/voipms/acct/api")
        for bad in ("hunter2", "https://bao/x", "user@host/x"):
            with self.assertRaises(ValidationError):
                validate_openbao_ref(bad)

    def test_number(self) -> None:
        validate_number("5555550101")
        validate_number("15555550101")
        for bad in ("", "555-555-0101", "+15555550101", "555555010", "1234567890123456"):
            with self.assertRaises(ValidationError):
                validate_number(bad)

    def test_extension(self) -> None:
        validate_extension("101")
        for bad in ("", "1", "10a", "123456789"):
            with self.assertRaises(ValidationError):
                validate_extension(bad)

    def test_codecs(self) -> None:
        validate_codecs("")
        validate_codecs("ulaw;g722")
        for bad in ("ulaw,g722", "ULAW", "ulaw;"):
            with self.assertRaises(ValidationError):
                validate_codecs(bad)


class SipTrunkTest(TestCase):
    def test_password_trunk_needs_its_ref(self) -> None:
        trunk = SipTrunk(account=make_account(), username="pbx", auth=TrunkAuthChoices.PASSWORD)
        with self.assertRaises(ValidationError):
            trunk.full_clean()
        trunk.password_ref = "prod/x/external/voipms/a/sip-pbx"
        trunk.full_clean()

    def test_ip_trunk_needs_no_ref(self) -> None:
        SipTrunk(account=make_account(), username="pbx", auth=TrunkAuthChoices.IP).full_clean()

    def test_username_unique_per_account(self) -> None:
        acct = make_account()
        SipTrunk.objects.create(account=acct, username="pbx", auth=TrunkAuthChoices.IP)
        SipTrunk.objects.create(account=make_account("other"), username="pbx", auth=TrunkAuthChoices.IP)
        with self.assertRaises(IntegrityError), transaction.atomic():
            SipTrunk.objects.create(account=acct, username="pbx", auth=TrunkAuthChoices.IP)


class E911AddressTest(TestCase):
    def _address(self, **kw: Any) -> E911Address:
        base = {
            "name": "office",
            "full_name": "Example Co",
            "street_number": "100",
            "street_name": "Main St",
            "city": "Edmonton",
            "state": "AB",
            "postal_code": "T5J 0A1",
            "email": "ops@example.com",
        }
        return E911Address(**{**base, **kw})

    def test_unit_needs_type_and_number(self) -> None:
        self._address().full_clean()
        self._address(address_type="Lot", address_number="1A").full_clean()
        for kw in ({"address_type": "Lot"}, {"address_number": "1A"}):
            with self.assertRaises(ValidationError):
                self._address(**kw).full_clean()

    def test_address_type_is_a_known_unit(self) -> None:
        with self.assertRaises(ValidationError):
            self._address(address_type="Hut", address_number="1").full_clean()


class PhoneNumberTest(TestCase):
    acct: CarrierAccount
    ext: Extension
    pbx: VirtualMachine
    trunk: SipTrunk

    def setUp(self) -> None:
        self.pbx = make_vm("pbx")
        self.acct = make_account()
        self.trunk = SipTrunk.objects.create(account=self.acct, username="pbx", pbx=self.pbx, auth=TrunkAuthChoices.IP)
        self.ext = Extension.objects.create(pbx=self.pbx, number="101", name="Cell")

    def test_trunk_must_be_on_the_numbers_account(self) -> None:
        other = SipTrunk.objects.create(account=make_account("other"), username="x", auth=TrunkAuthChoices.IP)
        with self.assertRaises(ValidationError):
            PhoneNumber(number="5555550101", account=self.acct, trunk=other).full_clean()
        PhoneNumber(number="5555550101", account=self.acct, trunk=self.trunk).full_clean()

    def test_destination_must_be_on_the_trunks_pbx(self) -> None:
        elsewhere = Extension.objects.create(pbx=make_vm("pbx2"), number="101", name="Desk")
        with self.assertRaises(ValidationError):
            PhoneNumber(number="5555550101", account=self.acct, trunk=self.trunk, destination=elsewhere).full_clean()
        PhoneNumber(number="5555550101", account=self.acct, trunk=self.trunk, destination=self.ext).full_clean()

    def test_number_is_unique(self) -> None:
        PhoneNumber.objects.create(number="5555550101", account=self.acct)
        with self.assertRaises(IntegrityError), transaction.atomic():
            PhoneNumber.objects.create(number="5555550101", account=self.acct)

    def test_extension_number_unique_per_pbx(self) -> None:
        Extension.objects.create(pbx=make_vm("pbx2"), number="101", name="Other")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Extension.objects.create(pbx=self.pbx, number="101", name="Dup")

    def test_outbound_number_round_trip(self) -> None:
        num = PhoneNumber.objects.create(number="5555550101", account=self.acct, destination=self.ext)
        self.ext.outbound_number = num
        self.ext.save()
        self.assertEqual(list(num.outbound_extensions.all()), [self.ext])
        self.assertEqual(list(self.ext.inbound_numbers.all()), [num])

    def test_filter_by_tenant_and_trunk(self) -> None:
        biz = Tenant.objects.create(name="Example Co", slug="example-co")
        a = PhoneNumber.objects.create(number="5555550101", account=self.acct, tenant=biz, trunk=self.trunk)
        PhoneNumber.objects.create(number="5555550102", account=self.acct)
        qs = PhoneNumber.objects.all()
        self.assertEqual(list(PhoneNumberFilterSet({"tenant_id": [biz.pk]}, qs).qs), [a])
        self.assertEqual(list(PhoneNumberFilterSet({"trunk_id": [self.trunk.pk]}, qs).qs), [a])
