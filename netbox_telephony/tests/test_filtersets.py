# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``q`` search of each FilterSet, against a real test database (no mocks)."""

from django.test import TestCase

from netbox_telephony.choices import CarrierChoices, TrunkAuthChoices
from netbox_telephony.filtersets import (
    CarrierAccountFilterSet,
    E911AddressFilterSet,
    ExtensionFilterSet,
    PhoneNumberFilterSet,
    SipTrunkFilterSet,
)
from netbox_telephony.models import CarrierAccount, E911Address, Extension, PhoneNumber, SipTrunk

from .test_models import make_account, make_vm


class SearchTest(TestCase):
    def test_carrier_account_search_matches_name_and_description(self) -> None:
        a = CarrierAccount.objects.create(name="alpha", carrier=CarrierChoices.VOIPMS, description="main line")
        CarrierAccount.objects.create(name="beta", carrier=CarrierChoices.VOIPMS)
        qs = CarrierAccount.objects.all()
        self.assertEqual(list(CarrierAccountFilterSet({"q": "alph"}, qs).qs), [a])
        self.assertEqual(list(CarrierAccountFilterSet({"q": "main"}, qs).qs), [a])

    def test_sip_trunk_search_matches_username_and_description(self) -> None:
        acct = make_account()
        t = SipTrunk.objects.create(account=acct, username="front", auth=TrunkAuthChoices.IP, description="primary")
        SipTrunk.objects.create(account=acct, username="back", auth=TrunkAuthChoices.IP)
        qs = SipTrunk.objects.all()
        self.assertEqual(list(SipTrunkFilterSet({"q": "fron"}, qs).qs), [t])
        self.assertEqual(list(SipTrunkFilterSet({"q": "primary"}, qs).qs), [t])

    def test_e911_address_search_matches_name_full_name_and_street(self) -> None:
        base = {
            "street_number": "100",
            "city": "Edmonton",
            "state": "AB",
            "postal_code": "T5J 0A1",
            "email": "ops@example.com",
        }
        a = E911Address.objects.create(name="office", full_name="Example Co", street_name="Main St", **base)
        E911Address.objects.create(name="depot", full_name="Other Inc", street_name="Side Rd", **base)
        qs = E911Address.objects.all()
        for term in ("offic", "Example", "Main"):
            self.assertEqual(list(E911AddressFilterSet({"q": term}, qs).qs), [a], term)

    def test_extension_search_matches_number_and_name(self) -> None:
        pbx = make_vm("pbx")
        e = Extension.objects.create(pbx=pbx, number="101", name="Cell")
        Extension.objects.create(pbx=pbx, number="202", name="Desk")
        qs = Extension.objects.all()
        self.assertEqual(list(ExtensionFilterSet({"q": "101"}, qs).qs), [e])
        self.assertEqual(list(ExtensionFilterSet({"q": "cel"}, qs).qs), [e])

    def test_phone_number_search_matches_number_and_description(self) -> None:
        acct = make_account()
        n = PhoneNumber.objects.create(number="5555550101", account=acct, description="sales")
        PhoneNumber.objects.create(number="5555550102", account=acct)
        qs = PhoneNumber.objects.all()
        self.assertEqual(list(PhoneNumberFilterSet({"q": "0101"}, qs).qs), [n])
        self.assertEqual(list(PhoneNumberFilterSet({"q": "sales"}, qs).qs), [n])
