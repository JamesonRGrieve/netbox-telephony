# SPDX-License-Identifier: AGPL-3.0-or-later
from typing import Any

from dcim.models import Site
from django.db.models import Model
from netbox.forms import NetBoxModelFilterSetForm, NetBoxModelForm
from tenancy.models import Tenant
from utilities.forms.fields import DynamicModelChoiceField, TagFilterField
from virtualization.models import VirtualMachine

from .models import CarrierAccount, E911Address, Extension, PhoneNumber, SipTrunk

# Edit-form fields per model, and the FK fields that get a dynamic (API-backed) chooser.
FORM_FIELDS: dict[type[Model], list[str]] = {
    CarrierAccount: ["name", "carrier", "tenant", "account_id", "api_ref", "description", "tags"],
    SipTrunk: [
        "account",
        "username",
        "pbx",
        "auth",
        "device_type",
        "server",
        "codecs",
        "dtmf",
        "nat",
        "international",
        "international_route",
        "canada_route",
        "music_on_hold",
        "password_ref",
        "description",
        "tags",
    ],
    E911Address: [
        "name",
        "full_name",
        "street_number",
        "street_name",
        "address_type",
        "address_number",
        "city",
        "state",
        "country",
        "postal_code",
        "language",
        "email",
        "other_info",
        "site",
        "tags",
    ],
    Extension: ["pbx", "number", "name", "tenant", "secret_ref", "outbound_number", "description", "tags"],
    PhoneNumber: [
        "number",
        "account",
        "tenant",
        "trunk",
        "e911_address",
        "destination",
        "cnam",
        "sms",
        "description",
        "tags",
    ],
}
_FK_QUERYSETS = {
    "account": CarrierAccount.objects.all,
    "tenant": Tenant.objects.all,
    "pbx": VirtualMachine.objects.all,
    "trunk": SipTrunk.objects.all,
    "e911_address": E911Address.objects.all,
    "destination": Extension.objects.all,
    "outbound_number": PhoneNumber.objects.all,
    "site": Site.objects.all,
}
# Optional FKs per model; every other FK in FORM_FIELDS is required.
OPTIONAL_FKS: dict[type[Model], set[str]] = {
    CarrierAccount: {"tenant"},
    SipTrunk: {"pbx"},
    E911Address: {"site"},
    Extension: {"tenant", "outbound_number"},
    PhoneNumber: {"tenant", "trunk", "e911_address", "destination"},
}


def _model_form(model: type[Model]) -> type[NetBoxModelForm]:
    attrs: dict[str, Any] = {
        fk: DynamicModelChoiceField(queryset=_FK_QUERYSETS[fk](), required=fk not in OPTIONAL_FKS[model])
        for fk in FORM_FIELDS[model]
        if fk in _FK_QUERYSETS
    }
    attrs["Meta"] = type("Meta", (), {"model": model, "fields": FORM_FIELDS[model]})
    return type(f"{model.__name__}Form", (NetBoxModelForm,), attrs)


def _filter_form(model: type[Model]) -> type[NetBoxModelFilterSetForm]:
    return type(
        f"{model.__name__}FilterForm", (NetBoxModelFilterSetForm,), {"model": model, "tag": TagFilterField(model)}
    )


MODEL_FORMS = {m: _model_form(m) for m in FORM_FIELDS}
FILTER_FORMS = {m: _filter_form(m) for m in FORM_FIELDS}
