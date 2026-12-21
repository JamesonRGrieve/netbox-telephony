# SPDX-License-Identifier: AGPL-3.0-or-later
"""Global search: NetBox's search box finds these records by name first, then by their other text."""

from __future__ import annotations

from netbox.search import SearchIndex

from .models import CarrierAccount, E911Address, Extension, PhoneNumber, SipTrunk


class CarrierAccountIndex(SearchIndex):
    model = CarrierAccount
    fields: tuple[tuple[str, int], ...] = (("name", 100), ("account_id", 150), ("description", 500))
    display_attrs: tuple[str, ...] = ("description",)


class E911AddressIndex(SearchIndex):
    model = E911Address
    fields: tuple[tuple[str, int], ...] = (("name", 100), ("full_name", 150), ("street_name", 300), ("city", 300))
    display_attrs: tuple[str, ...] = ()


class ExtensionIndex(SearchIndex):
    model = Extension
    fields: tuple[tuple[str, int], ...] = (("number", 100), ("name", 150), ("description", 500))
    display_attrs: tuple[str, ...] = ("description",)


class PhoneNumberIndex(SearchIndex):
    model = PhoneNumber
    fields: tuple[tuple[str, int], ...] = (("number", 100), ("description", 500))
    display_attrs: tuple[str, ...] = ("description",)


class SipTrunkIndex(SearchIndex):
    model = SipTrunk
    fields: tuple[tuple[str, int], ...] = (("username", 100), ("server", 150), ("description", 500))
    display_attrs: tuple[str, ...] = ("description",)


indexes: tuple[type[SearchIndex], ...] = (
    CarrierAccountIndex,
    E911AddressIndex,
    ExtensionIndex,
    PhoneNumberIndex,
    SipTrunkIndex,
)
