# SPDX-License-Identifier: AGPL-3.0-or-later
"""Telephony models: carrier accounts, SIP trunks, phone numbers, e911 addresses and PBX extensions.

- :class:`CarrierAccount` is one account at a SIP carrier (VoIP.ms), owned by a tenant.
- :class:`SipTrunk` is a carrier sub-account a PBX (a NetBox VM) registers as.
- :class:`E911Address` is a civic address registered for emergency calls.
- :class:`Extension` is one extension on a PBX: a desk phone, a softphone on a cell.
- :class:`PhoneNumber` is a DID on a carrier account: the business (tenant) it answers for, the
  trunk the carrier sends it down, its e911 address, and where the PBX sends its calls.

The ``voipms`` OpenTofu provider realizes the carrier side (trunks, number routing, e911); the
``freepbx`` provider realizes the PBX side (trunk, extensions, inbound routes).

SECRET POLICY: no password or API key is ever a field. ``*_ref`` fields hold OpenBao KV paths and are
validated by :func:`validate_openbao_ref`.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, ClassVar

from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from netbox.models import NetBoxModel
from netbox_services.validators import validate_openbao_ref  # N8: services owns the rule; re-exported for migrations

from .choices import (
    AddressTypeChoices,
    CarrierChoices,
    CountryChoices,
    DTMFChoices,
    LanguageChoices,
    NATChoices,
    RouteChoices,
    TrunkAuthChoices,
    TrunkDeviceChoices,
)

if TYPE_CHECKING:
    from dcim.models import Site
    from tenancy.models import Tenant
    from virtualization.models import VirtualMachine

_DIGITS = re.compile(r"[0-9]{10,15}")
_EXTENSION = re.compile(r"[0-9]{2,8}")
_CODEC = re.compile(r"[a-z0-9]+(;[a-z0-9]+)*")

if TYPE_CHECKING:
    from django.db.models.manager import RelatedManager


def validate_number(value: str | None) -> None:
    """A phone number as digits only, 10 to 15 of them (NANP without the 1, or E.164 without +)."""
    if not _DIGITS.fullmatch(value or ""):
        raise ValidationError("Must be 10 to 15 digits, with no spaces, dashes or +.")


def validate_extension(value: str | None) -> None:
    if not _EXTENSION.fullmatch(value or ""):
        raise ValidationError("Must be 2 to 8 digits.")


def validate_codecs(value: str | None) -> None:
    """Codec names joined by ``;`` in preference order (``ulaw;g722``). Blank is the carrier default."""
    if value and not _CODEC.fullmatch(value):
        raise ValidationError("Must be lowercase codec names joined by ';', e.g. ulaw;g722.")


class _Base(NetBoxModel):
    class Meta:
        abstract = True

    def get_absolute_url(self) -> str:
        return reverse(f"plugins:netbox_telephony:{self._meta.model_name}", args=[self.pk])


class CarrierAccount(_Base):
    name: models.CharField[str] = models.CharField(max_length=100, unique=True)
    carrier: models.CharField[str] = models.CharField(max_length=16, choices=CarrierChoices)
    tenant: models.ForeignKey[Tenant | None] = models.ForeignKey(
        "tenancy.Tenant", on_delete=models.PROTECT, null=True, blank=True, related_name="carrier_accounts"
    )
    account_id: models.CharField[str] = models.CharField(
        max_length=32, blank=True, help_text="The carrier's id for the account (VoIP.ms: the main account number)."
    )
    api_ref: models.CharField[str] = models.CharField(
        max_length=255,
        blank=True,
        validators=[validate_openbao_ref],
        help_text="OpenBao path of the API credential (an `api` leaf: key, secret, endpoint).",
    )
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)

    class Meta(_Base.Meta):
        ordering: ClassVar[list[str]] = ["name"]

    def __str__(self) -> str:
        return self.name

    def get_carrier_color(self) -> str | None:
        return CarrierChoices.colors.get(self.carrier)


class SipTrunk(_Base):
    if TYPE_CHECKING:
        account_id: int
        pbx_id: int | None

    account: models.ForeignKey[CarrierAccount] = models.ForeignKey(
        CarrierAccount, on_delete=models.PROTECT, related_name="trunks"
    )
    username: models.CharField[str] = models.CharField(
        max_length=64, help_text="The sub-account's name at the carrier."
    )
    pbx: models.ForeignKey[VirtualMachine | None] = models.ForeignKey(
        "virtualization.VirtualMachine",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="sip_trunks",
        help_text="The PBX that registers as this trunk.",
    )
    auth: models.CharField[str] = models.CharField(
        max_length=16, choices=TrunkAuthChoices, default=TrunkAuthChoices.PASSWORD
    )
    device_type: models.CharField[str] = models.CharField(
        max_length=16, choices=TrunkDeviceChoices, default=TrunkDeviceChoices.PBX
    )
    server: models.CharField[str] = models.CharField(
        max_length=100, blank=True, help_text="The carrier server it registers to."
    )
    codecs: models.CharField[str] = models.CharField(max_length=100, blank=True, validators=[validate_codecs])
    dtmf: models.CharField[str] = models.CharField(max_length=16, choices=DTMFChoices, default=DTMFChoices.RFC2833)
    nat: models.CharField[str] = models.CharField(max_length=8, choices=NATChoices, default=NATChoices.YES)
    international: models.BooleanField[bool] = models.BooleanField(
        default=False, help_text="Allow international calls."
    )
    international_route: models.CharField[str] = models.CharField(
        max_length=16, choices=RouteChoices, default=RouteChoices.VALUE
    )
    canada_route: models.CharField[str] = models.CharField(
        max_length=16, choices=RouteChoices, default=RouteChoices.VALUE
    )
    music_on_hold: models.CharField[str] = models.CharField(max_length=64, blank=True)
    password_ref: models.CharField[str] = models.CharField(
        max_length=255,
        blank=True,
        validators=[validate_openbao_ref],
        help_text="OpenBao path of the SIP password (needed unless auth is static IP).",
    )
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)

    class Meta(_Base.Meta):
        ordering: ClassVar[list[str]] = ["account", "username"]
        verbose_name = "SIP trunk"
        constraints: tuple[models.UniqueConstraint, ...] = (
            models.UniqueConstraint(fields=["account", "username"], name="telephony_trunk_unique_username"),
        )

    def __str__(self) -> str:
        return f"{self.account} {self.username}"

    def clean(self) -> None:
        super().clean()
        if self.auth == TrunkAuthChoices.PASSWORD and not self.password_ref:
            raise ValidationError({"password_ref": "A password-authenticated trunk needs its OpenBao path."})


class E911Address(_Base):
    name: models.CharField[str] = models.CharField(max_length=100, unique=True, help_text="A label for the address.")
    full_name: models.CharField[str] = models.CharField(max_length=100, help_text="The name emergency services see.")
    street_number: models.CharField[str] = models.CharField(max_length=16)
    street_name: models.CharField[str] = models.CharField(max_length=100)
    address_type: models.CharField[str] = models.CharField(
        max_length=16, choices=AddressTypeChoices, blank=True, help_text="Unit designator (with address_number)."
    )
    address_number: models.CharField[str] = models.CharField(max_length=16, blank=True)
    city: models.CharField[str] = models.CharField(max_length=100)
    state: models.CharField[str] = models.CharField(max_length=2, help_text="Province or state code (AB).")
    country: models.CharField[str] = models.CharField(max_length=2, choices=CountryChoices, default=CountryChoices.CA)
    postal_code: models.CharField[str] = models.CharField(max_length=10)
    language: models.CharField[str] = models.CharField(
        max_length=2, choices=LanguageChoices, default=LanguageChoices.EN
    )
    email: models.EmailField[str] = models.EmailField(help_text="Where the e911 service sends notices.")
    other_info: models.CharField[str] = models.CharField(max_length=100, blank=True)
    site: models.ForeignKey[Site | None] = models.ForeignKey(
        "dcim.Site", on_delete=models.SET_NULL, null=True, blank=True, related_name="e911_addresses"
    )

    class Meta(_Base.Meta):
        ordering: ClassVar[list[str]] = ["name"]
        verbose_name = "E911 address"
        verbose_name_plural = "E911 addresses"

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        super().clean()
        if bool(self.address_type) != bool(self.address_number):
            raise ValidationError({"address_number": "A unit needs both its type and its number."})


class Extension(_Base):
    if TYPE_CHECKING:
        pbx_id: int
        inbound_numbers: RelatedManager[PhoneNumber]

    pbx: models.ForeignKey[VirtualMachine] = models.ForeignKey(
        "virtualization.VirtualMachine", on_delete=models.PROTECT, related_name="extensions"
    )
    number: models.CharField[str] = models.CharField(max_length=8, validators=[validate_extension])
    name: models.CharField[str] = models.CharField(max_length=100)
    tenant: models.ForeignKey[Tenant | None] = models.ForeignKey(
        "tenancy.Tenant", on_delete=models.SET_NULL, null=True, blank=True, related_name="extensions"
    )
    secret_ref: models.CharField[str] = models.CharField(
        max_length=255, blank=True, validators=[validate_openbao_ref], help_text="OpenBao path of its SIP password."
    )
    outbound_number: models.ForeignKey[PhoneNumber | None] = models.ForeignKey(
        "PhoneNumber",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="outbound_extensions",
        help_text="The number its outgoing calls show.",
    )
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)

    class Meta(_Base.Meta):
        ordering: ClassVar[list[str]] = ["pbx", "number"]
        constraints: tuple[models.UniqueConstraint, ...] = (
            models.UniqueConstraint(fields=["pbx", "number"], name="telephony_extension_unique_number"),
        )

    def __str__(self) -> str:
        return f"{self.number} {self.name}"


class PhoneNumber(_Base):
    if TYPE_CHECKING:
        account_id: int
        trunk_id: int | None
        destination_id: int | None
        outbound_extensions: RelatedManager[Extension]

    number: models.CharField[str] = models.CharField(max_length=15, unique=True, validators=[validate_number])
    account: models.ForeignKey[CarrierAccount] = models.ForeignKey(
        CarrierAccount, on_delete=models.PROTECT, related_name="numbers"
    )
    tenant: models.ForeignKey[Tenant | None] = models.ForeignKey(
        "tenancy.Tenant",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="phone_numbers",
        help_text="The business the number answers for.",
    )
    trunk: models.ForeignKey[SipTrunk | None] = models.ForeignKey(
        SipTrunk,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="numbers",
        help_text="The trunk the carrier sends its calls down. Unset: the carrier's routing is not managed.",
    )
    e911_address: models.ForeignKey[E911Address | None] = models.ForeignKey(
        E911Address, on_delete=models.PROTECT, null=True, blank=True, related_name="numbers"
    )
    destination: models.ForeignKey[Extension | None] = models.ForeignKey(
        Extension,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inbound_numbers",
        help_text="The extension its calls ring on the PBX.",
    )
    cnam: models.BooleanField[bool] = models.BooleanField(
        default=False, help_text="Look up caller names (billed per lookup)."
    )
    sms: models.BooleanField[bool] = models.BooleanField(default=False)
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)

    class Meta(_Base.Meta):
        ordering: ClassVar[list[str]] = ["number"]

    def __str__(self) -> str:
        return self.number

    def clean(self) -> None:
        super().clean()
        trunk = self.trunk
        destination = self.destination
        if trunk is not None and self.account_id and trunk.account_id != self.account_id:
            raise ValidationError({"trunk": "The trunk must be on the number's carrier account."})
        if destination is not None and trunk is not None and trunk.pbx_id and destination.pbx_id != trunk.pbx_id:
            raise ValidationError({"destination": "The extension must be on the PBX the trunk serves."})


MODELS = (CarrierAccount, SipTrunk, E911Address, Extension, PhoneNumber)
