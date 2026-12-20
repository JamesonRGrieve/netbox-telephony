# SPDX-License-Identifier: AGPL-3.0-or-later
from functools import partial
from typing import Any

from dcim.api.serializers import SiteSerializer
from django.db.models import Model
from netbox.api.serializers import NetBoxModelSerializer
from rest_framework import serializers
from rest_framework.serializers import BaseSerializer
from tenancy.api.serializers import TenantSerializer
from virtualization.api.serializers import VirtualMachineSerializer

from ..forms import FORM_FIELDS, OPTIONAL_FKS
from ..models import CarrierAccount, E911Address, Extension, PhoneNumber, SipTrunk

_META = ["id", "url", "display"]
_TAIL = ["tags", "custom_fields", "created", "last_updated"]


def _nested(model: type[Model]) -> type[NetBoxModelSerializer]:
    """The brief (nested) serializer of a plugin model, used by the models that point at it."""
    name = model._meta.model_name
    return type(
        f"Nested{model.__name__}Serializer",
        (NetBoxModelSerializer,),
        {
            "url": serializers.HyperlinkedIdentityField(view_name=f"plugins-api:netbox_telephony-api:{name}-detail"),
            "Meta": type("Meta", (), {"model": model, "fields": _META, "brief_fields": _META}),
        },
    )


_NESTED: dict[type[Model], type[NetBoxModelSerializer]] = {
    m: _nested(m) for m in (CarrierAccount, SipTrunk, E911Address, Extension, PhoneNumber)
}
_FK_SERIALIZERS: dict[str, partial[BaseSerializer[Any]]] = {
    "account": partial(_NESTED[CarrierAccount], nested=True),
    "tenant": partial(TenantSerializer, nested=True),
    "pbx": partial(VirtualMachineSerializer, nested=True),
    "trunk": partial(_NESTED[SipTrunk], nested=True),
    "e911_address": partial(_NESTED[E911Address], nested=True),
    "destination": partial(_NESTED[Extension], nested=True),
    "outbound_number": partial(_NESTED[PhoneNumber], nested=True),
    "site": partial(SiteSerializer, nested=True),
}


def _serializer(model: type[Model]) -> type[NetBoxModelSerializer]:
    name = model._meta.model_name
    fields = [f for f in FORM_FIELDS[model] if f != "tags"]
    attrs: dict[str, Any] = {
        "url": serializers.HyperlinkedIdentityField(view_name=f"plugins-api:netbox_telephony-api:{name}-detail")
    }
    for f in fields:
        if f in _FK_SERIALIZERS:
            optional = f in OPTIONAL_FKS[model]
            attrs[f] = _FK_SERIALIZERS[f](required=not optional, allow_null=optional)
    attrs["Meta"] = type(
        "Meta", (), {"model": model, "fields": _META + fields + _TAIL, "brief_fields": _META + fields[:2]}
    )
    return type(f"{model.__name__}Serializer", (NetBoxModelSerializer,), attrs)


SERIALIZERS = {m: _serializer(m) for m in FORM_FIELDS}

# NetBox resolves a model's serializer by name (utilities.api.get_serializer_for_model), so each
# generated class is also a module-level name.
globals().update({cls.__name__: cls for cls in SERIALIZERS.values()})
