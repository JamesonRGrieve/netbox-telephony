# SPDX-License-Identifier: AGPL-3.0-or-later
# Hand-authored initial migration (NetBox disables makemigrations in production). Verify with:
#   python manage.py makemigrations netbox_telephony --check --dry-run   (on a dev NetBox)
# Core apps are named by `__first__`: NetBox 4.6 squashes their initial migrations under other names.
# Standalone: depends on no other plugin's migrations. Extension.outbound_number is added after
# PhoneNumber exists (the two point at each other).
from __future__ import annotations

from typing import TYPE_CHECKING

import django.db.models.deletion
import taggit.managers
import utilities.json
from django.db import migrations, models

import netbox_telephony.choices
import netbox_telephony.models

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation

_BASE = [
    ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
    ("created", models.DateTimeField(auto_now_add=True, blank=True, null=True)),
    ("last_updated", models.DateTimeField(auto_now=True, blank=True, null=True)),
    ("custom_field_data", models.JSONField(blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder)),
]

_CASCADE = django.db.models.deletion.CASCADE
_PROTECT = django.db.models.deletion.PROTECT
_SET_NULL = django.db.models.deletion.SET_NULL


def _tags():
    return ("tags", taggit.managers.TaggableManager(through="extras.TaggedItem", to="extras.Tag"))


def _ref(help_text=""):
    return models.CharField(
        blank=True, help_text=help_text, max_length=255, validators=[netbox_telephony.models.validate_openbao_ref]
    )


def _route():
    return models.CharField(choices=netbox_telephony.choices.RouteChoices, default="value", max_length=16)


class Migration(migrations.Migration):
    initial: bool = True
    dependencies: list[tuple[str, str]] = [
        ("dcim", "__first__"),
        ("extras", "__first__"),
        ("tenancy", "__first__"),
        ("virtualization", "__first__"),
    ]
    operations: list[Operation] = [
        migrations.CreateModel(
            name="CarrierAccount",
            fields=[
                *_BASE,
                ("name", models.CharField(max_length=100, unique=True)),
                ("carrier", models.CharField(choices=netbox_telephony.choices.CarrierChoices, max_length=16)),
                (
                    "account_id",
                    models.CharField(
                        blank=True,
                        help_text="The carrier's id for the account (VoIP.ms: the main account number).",
                        max_length=32,
                    ),
                ),
                ("api_ref", _ref("OpenBao path of the API credential (an `api` leaf: key, secret, endpoint).")),
                ("description", models.CharField(blank=True, max_length=200)),
                (
                    "tenant",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=_PROTECT,
                        related_name="carrier_accounts",
                        to="tenancy.tenant",
                    ),
                ),
                _tags(),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="SipTrunk",
            fields=[
                *_BASE,
                ("username", models.CharField(help_text="The sub-account's name at the carrier.", max_length=64)),
                (
                    "auth",
                    models.CharField(
                        choices=netbox_telephony.choices.TrunkAuthChoices, default="password", max_length=16
                    ),
                ),
                (
                    "device_type",
                    models.CharField(choices=netbox_telephony.choices.TrunkDeviceChoices, default="pbx", max_length=16),
                ),
                (
                    "server",
                    models.CharField(blank=True, help_text="The carrier server it registers to.", max_length=100),
                ),
                (
                    "codecs",
                    models.CharField(blank=True, max_length=100, validators=[netbox_telephony.models.validate_codecs]),
                ),
                (
                    "dtmf",
                    models.CharField(choices=netbox_telephony.choices.DTMFChoices, default="rfc2833", max_length=16),
                ),
                ("nat", models.CharField(choices=netbox_telephony.choices.NATChoices, default="yes", max_length=8)),
                ("international", models.BooleanField(default=False, help_text="Allow international calls.")),
                ("international_route", _route()),
                ("canada_route", _route()),
                ("music_on_hold", models.CharField(blank=True, max_length=64)),
                ("password_ref", _ref("OpenBao path of the SIP password (needed unless auth is static IP).")),
                ("description", models.CharField(blank=True, max_length=200)),
                (
                    "account",
                    models.ForeignKey(on_delete=_PROTECT, related_name="trunks", to="netbox_telephony.carrieraccount"),
                ),
                (
                    "pbx",
                    models.ForeignKey(
                        blank=True,
                        help_text="The PBX that registers as this trunk.",
                        null=True,
                        on_delete=_PROTECT,
                        related_name="sip_trunks",
                        to="virtualization.virtualmachine",
                    ),
                ),
                _tags(),
            ],
            options={"ordering": ["account", "username"]},
        ),
        migrations.AddConstraint(
            model_name="siptrunk",
            constraint=models.UniqueConstraint(fields=("account", "username"), name="telephony_trunk_unique_username"),
        ),
        migrations.CreateModel(
            name="E911Address",
            fields=[
                *_BASE,
                ("name", models.CharField(help_text="A label for the address.", max_length=100, unique=True)),
                ("full_name", models.CharField(help_text="The name emergency services see.", max_length=100)),
                ("street_number", models.CharField(max_length=16)),
                ("street_name", models.CharField(max_length=100)),
                (
                    "address_type",
                    models.CharField(
                        blank=True,
                        choices=netbox_telephony.choices.AddressTypeChoices,
                        help_text="Unit designator (with address_number).",
                        max_length=16,
                    ),
                ),
                ("address_number", models.CharField(blank=True, max_length=16)),
                ("city", models.CharField(max_length=100)),
                ("state", models.CharField(help_text="Province or state code (AB).", max_length=2)),
                (
                    "country",
                    models.CharField(choices=netbox_telephony.choices.CountryChoices, default="CA", max_length=2),
                ),
                ("postal_code", models.CharField(max_length=10)),
                (
                    "language",
                    models.CharField(choices=netbox_telephony.choices.LanguageChoices, default="EN", max_length=2),
                ),
                ("email", models.EmailField(help_text="Where the e911 service sends notices.", max_length=254)),
                ("other_info", models.CharField(blank=True, max_length=100)),
                (
                    "site",
                    models.ForeignKey(
                        blank=True, null=True, on_delete=_SET_NULL, related_name="e911_addresses", to="dcim.site"
                    ),
                ),
                _tags(),
            ],
            options={"ordering": ["name"], "verbose_name": "E911 address", "verbose_name_plural": "E911 addresses"},
        ),
        migrations.CreateModel(
            name="Extension",
            fields=[
                *_BASE,
                ("number", models.CharField(max_length=8, validators=[netbox_telephony.models.validate_extension])),
                ("name", models.CharField(max_length=100)),
                ("secret_ref", _ref("OpenBao path of its SIP password.")),
                ("description", models.CharField(blank=True, max_length=200)),
                (
                    "pbx",
                    models.ForeignKey(
                        on_delete=_PROTECT, related_name="extensions", to="virtualization.virtualmachine"
                    ),
                ),
                (
                    "tenant",
                    models.ForeignKey(
                        blank=True, null=True, on_delete=_SET_NULL, related_name="extensions", to="tenancy.tenant"
                    ),
                ),
                _tags(),
            ],
            options={"ordering": ["pbx", "number"]},
        ),
        migrations.AddConstraint(
            model_name="extension",
            constraint=models.UniqueConstraint(fields=("pbx", "number"), name="telephony_extension_unique_number"),
        ),
        migrations.CreateModel(
            name="PhoneNumber",
            fields=[
                *_BASE,
                (
                    "number",
                    models.CharField(max_length=15, unique=True, validators=[netbox_telephony.models.validate_number]),
                ),
                ("cnam", models.BooleanField(default=False, help_text="Look up caller names (billed per lookup).")),
                ("sms", models.BooleanField(default=False)),
                ("description", models.CharField(blank=True, max_length=200)),
                (
                    "account",
                    models.ForeignKey(on_delete=_PROTECT, related_name="numbers", to="netbox_telephony.carrieraccount"),
                ),
                (
                    "tenant",
                    models.ForeignKey(
                        blank=True,
                        help_text="The business the number answers for.",
                        null=True,
                        on_delete=_PROTECT,
                        related_name="phone_numbers",
                        to="tenancy.tenant",
                    ),
                ),
                (
                    "trunk",
                    models.ForeignKey(
                        blank=True,
                        help_text="The trunk the carrier sends its calls down. Unset: the carrier's routing is not managed.",
                        null=True,
                        on_delete=_SET_NULL,
                        related_name="numbers",
                        to="netbox_telephony.siptrunk",
                    ),
                ),
                (
                    "e911_address",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=_PROTECT,
                        related_name="numbers",
                        to="netbox_telephony.e911address",
                    ),
                ),
                (
                    "destination",
                    models.ForeignKey(
                        blank=True,
                        help_text="The extension its calls ring on the PBX.",
                        null=True,
                        on_delete=_SET_NULL,
                        related_name="inbound_numbers",
                        to="netbox_telephony.extension",
                    ),
                ),
                _tags(),
            ],
            options={"ordering": ["number"]},
        ),
        migrations.AddField(
            model_name="extension",
            name="outbound_number",
            field=models.ForeignKey(
                blank=True,
                help_text="The number its outgoing calls show.",
                null=True,
                on_delete=_SET_NULL,
                related_name="outbound_extensions",
                to="netbox_telephony.phonenumber",
            ),
        ),
    ]
