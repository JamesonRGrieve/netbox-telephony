# SPDX-License-Identifier: AGPL-3.0-or-later
from collections.abc import Callable
from typing import Any

from dcim.api.serializers import SiteSerializer
from django.db.models import Model
from netbox.api.serializers import NetBoxModelSerializer
from rest_framework import serializers
from rest_framework.serializers import BaseSerializer
from tenancy.api.serializers import TenantSerializer
from virtualization.api.serializers import VirtualMachineSerializer

from ..forms import _OPTIONAL_FKS, FORM_FIELDS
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


_NESTED = {m: _nested(m) for m in (CarrierAccount, SipTrunk, E911Address, Extension, PhoneNumber)}
_FK_SERIALIZERS: dict[str, Callable[..., BaseSerializer[Any]]] = {
    "account": lambda **kw: _NESTED[CarrierAccount](nested=True, **kw),
    "tenant": lambda **kw: TenantSerializer(nested=True, **kw),
    "pbx": lambda **kw: VirtualMachineSerializer(nested=True, **kw),
    "trunk": lambda **kw: _NESTED[SipTrunk](nested=True, **kw),
    "e911_address": lambda **kw: _NESTED[E911Address](nested=True, **kw),
    "destination": lambda **kw: _NESTED[Extension](nested=True, **kw),
    "outbound_number": lambda **kw: _NESTED[PhoneNumber](nested=True, **kw),
    "site": lambda **kw: SiteSerializer(nested=True, **kw),
}


def _serializer(model: type[Model]) -> type[NetBoxModelSerializer]:
    name = model._meta.model_name
    fields = [f for f in FORM_FIELDS[model] if f != "tags"]
    attrs = {"url": serializers.HyperlinkedIdentityField(view_name=f"plugins-api:netbox_telephony-api:{name}-detail")}
    for f in fields:
        if f in _FK_SERIALIZERS:
            optional = f in _OPTIONAL_FKS[model]
            attrs[f] = _FK_SERIALIZERS[f](required=not optional, allow_null=optional)
    attrs["Meta"] = type(
        "Meta", (), {"model": model, "fields": _META + fields + _TAIL, "brief_fields": _META + fields[:2]}
    )
    return type(f"{model.__name__}Serializer", (NetBoxModelSerializer,), attrs)


SERIALIZERS = {m: _serializer(m) for m in FORM_FIELDS}

# NetBox resolves a model's serializer by name (utilities.api.get_serializer_for_model), so each
# generated class is also a module-level name.
globals().update({cls.__name__: cls for cls in SERIALIZERS.values()})
