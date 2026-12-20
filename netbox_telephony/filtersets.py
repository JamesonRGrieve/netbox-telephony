# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING

import django_filters
from dcim.models import Site
from django.db.models import Q
from netbox.filtersets import NetBoxModelFilterSet
from tenancy.models import Tenant
from virtualization.models import VirtualMachine

from . import choices
from .models import CarrierAccount, E911Address, Extension, PhoneNumber, SipTrunk

if TYPE_CHECKING:
    from django.db.models import Model, QuerySet

# django-filter does not derive `<fk>_id` from a bare FK in Meta.fields; NetBox convention is an
# explicit `<fk>_id` filter by PK.


def _fk(field: str, queryset: QuerySet[Model], label: str) -> django_filters.ModelMultipleChoiceFilter:
    return django_filters.ModelMultipleChoiceFilter(field_name=field, queryset=queryset, label=label)


class CarrierAccountFilterSet(NetBoxModelFilterSet):
    tenant_id: django_filters.ModelMultipleChoiceFilter = _fk("tenant", Tenant.objects.all(), "Tenant (ID)")
    carrier: django_filters.MultipleChoiceFilter = django_filters.MultipleChoiceFilter(choices=choices.CarrierChoices)

    class Meta:
        model = CarrierAccount
        fields: tuple[str, ...] = ("id", "name", "account_id")

    def search(self, queryset: QuerySet[CarrierAccount], name: str, value: str) -> QuerySet[CarrierAccount]:
        return queryset.filter(Q(name__icontains=value) | Q(description__icontains=value))


class SipTrunkFilterSet(NetBoxModelFilterSet):
    account_id: django_filters.ModelMultipleChoiceFilter = _fk(
        "account", CarrierAccount.objects.all(), "Carrier account (ID)"
    )
    pbx_id: django_filters.ModelMultipleChoiceFilter = _fk("pbx", VirtualMachine.objects.all(), "PBX (ID)")
    auth: django_filters.MultipleChoiceFilter = django_filters.MultipleChoiceFilter(choices=choices.TrunkAuthChoices)

    class Meta:
        model = SipTrunk
        fields: tuple[str, ...] = ("id", "username", "server")

    def search(self, queryset: QuerySet[SipTrunk], name: str, value: str) -> QuerySet[SipTrunk]:
        return queryset.filter(Q(username__icontains=value) | Q(description__icontains=value))


class E911AddressFilterSet(NetBoxModelFilterSet):
    site_id: django_filters.ModelMultipleChoiceFilter = _fk("site", Site.objects.all(), "Site (ID)")
    country: django_filters.MultipleChoiceFilter = django_filters.MultipleChoiceFilter(choices=choices.CountryChoices)

    class Meta:
        model = E911Address
        fields: tuple[str, ...] = ("id", "name", "city", "state", "postal_code")

    def search(self, queryset: QuerySet[E911Address], name: str, value: str) -> QuerySet[E911Address]:
        return queryset.filter(
            Q(name__icontains=value) | Q(full_name__icontains=value) | Q(street_name__icontains=value)
        )


class ExtensionFilterSet(NetBoxModelFilterSet):
    pbx_id: django_filters.ModelMultipleChoiceFilter = _fk("pbx", VirtualMachine.objects.all(), "PBX (ID)")
    tenant_id: django_filters.ModelMultipleChoiceFilter = _fk("tenant", Tenant.objects.all(), "Tenant (ID)")

    class Meta:
        model = Extension
        fields: tuple[str, ...] = ("id", "number", "name")

    def search(self, queryset: QuerySet[Extension], name: str, value: str) -> QuerySet[Extension]:
        return queryset.filter(Q(number__icontains=value) | Q(name__icontains=value))


class PhoneNumberFilterSet(NetBoxModelFilterSet):
    account_id: django_filters.ModelMultipleChoiceFilter = _fk(
        "account", CarrierAccount.objects.all(), "Carrier account (ID)"
    )
    tenant_id: django_filters.ModelMultipleChoiceFilter = _fk("tenant", Tenant.objects.all(), "Tenant (ID)")
    trunk_id: django_filters.ModelMultipleChoiceFilter = _fk("trunk", SipTrunk.objects.all(), "Trunk (ID)")
    e911_address_id: django_filters.ModelMultipleChoiceFilter = _fk(
        "e911_address", E911Address.objects.all(), "E911 address (ID)"
    )
    destination_id: django_filters.ModelMultipleChoiceFilter = _fk(
        "destination", Extension.objects.all(), "Destination extension (ID)"
    )

    class Meta:
        model = PhoneNumber
        fields: tuple[str, ...] = ("id", "number", "cnam", "sms")

    def search(self, queryset: QuerySet[PhoneNumber], name: str, value: str) -> QuerySet[PhoneNumber]:
        return queryset.filter(Q(number__icontains=value) | Q(description__icontains=value))
