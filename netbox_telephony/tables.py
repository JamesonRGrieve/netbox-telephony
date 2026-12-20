# SPDX-License-Identifier: AGPL-3.0-or-later
from typing import Any

import django_tables2 as tables
from django.db.models import Model
from netbox.tables import NetBoxTable, columns

from .forms import FORM_FIELDS

# Columns linkified when they hold a related object; choice columns get their colour badge.
_LINKED = {"account", "tenant", "pbx", "trunk", "e911_address", "destination", "outbound_number", "site"}
_CHOICES = {"carrier", "auth", "device_type", "dtmf", "nat", "international_route", "canada_route", "country"}


def _table(model: type[Model]) -> type[NetBoxTable]:
    name = model._meta.model_name
    shown = [f for f in FORM_FIELDS[model] if f != "tags"]
    attrs: dict[str, Any] = {
        "pk_link": tables.Column(accessor="pk", linkify=True, verbose_name="ID"),
        "tags": columns.TagColumn(url_name=f"plugins:netbox_telephony:{name}_list"),
    }
    for f in shown:
        if f in _LINKED:
            attrs[f] = tables.Column(linkify=True)
        elif f in _CHOICES:
            attrs[f] = columns.ChoiceFieldColumn()
    attrs["Meta"] = type(
        "Meta",
        (NetBoxTable.Meta,),
        {
            "model": model,
            "fields": ("pk", "id", "pk_link", *shown, "tags", "created", "last_updated"),
            "default_columns": ("pk_link", *shown[:6]),
        },
    )
    return type(f"{model.__name__}Table", (NetBoxTable,), attrs)


TABLES = {m: _table(m) for m in FORM_FIELDS}
