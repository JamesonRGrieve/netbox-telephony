# SPDX-License-Identifier: AGPL-3.0-or-later
"""Choice sets. Carrier-specific codes (VoIP.ms's getAuthTypes, getNAT, …) are mapped by the
realizing provider; these hold the carrier-neutral meaning."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any, ClassVar

from utilities.choices import ChoiceSet


class CarrierChoices(ChoiceSet):
    VOIPMS = "voipms"
    CHOICES: ClassVar[Sequence[tuple[Any, ...]]] = ((VOIPMS, "VoIP.ms", "blue"),)


class TrunkAuthChoices(ChoiceSet):
    PASSWORD = "password"
    IP = "ip"
    CHOICES: ClassVar[Sequence[tuple[Any, ...]]] = ((PASSWORD, "Username / password"), (IP, "Static IP"))


class TrunkDeviceChoices(ChoiceSet):
    PBX = "pbx"
    PHONE = "phone"
    CHOICES: ClassVar[Sequence[tuple[Any, ...]]] = ((PBX, "PBX / gateway"), (PHONE, "Phone / ATA / softphone"))


class DTMFChoices(ChoiceSet):
    AUTO = "auto"
    RFC2833 = "rfc2833"
    INBAND = "inband"
    INFO = "info"
    CHOICES: ClassVar[Sequence[tuple[Any, ...]]] = (
        (AUTO, "Auto"),
        (RFC2833, "RFC 2833"),
        (INBAND, "In-band"),
        (INFO, "SIP INFO"),
    )


class NATChoices(ChoiceSet):
    YES = "yes"
    NO = "no"
    ROUTE = "route"
    NEVER = "never"
    CHOICES: ClassVar[Sequence[tuple[Any, ...]]] = ((YES, "Yes"), (NO, "No"), (ROUTE, "Route"), (NEVER, "Never"))


class RouteChoices(ChoiceSet):
    VALUE = "value"
    PREMIUM = "premium"
    CHOICES: ClassVar[Sequence[tuple[Any, ...]]] = ((VALUE, "Value"), (PREMIUM, "Premium"))


class CountryChoices(ChoiceSet):
    CA = "CA"
    US = "US"
    CHOICES: ClassVar[Sequence[tuple[Any, ...]]] = ((CA, "Canada"), (US, "United States"))


class LanguageChoices(ChoiceSet):
    EN = "EN"
    FR = "FR"
    CHOICES: ClassVar[Sequence[tuple[Any, ...]]] = ((EN, "English"), (FR, "French"))


class AddressTypeChoices(ChoiceSet):
    """A unit designator, as e911 services take it (VoIP.ms e911AddressTypes)."""

    APARTMENT = "Apartment"
    BASEMENT = "Basement"
    BUILDING = "Building"
    DEPARTMENT = "Department"
    FLOOR = "Floor"
    FRONT = "Front"
    HANGER = "Hanger"
    KEY = "Key"
    LOBBY = "Lobby"
    LOT = "Lot"
    LOWER = "Lower"
    OFFICE = "Office"
    PENTHOUSE = "Penthouse"
    PIER = "Pier"
    REAR = "Rear"
    ROOM = "Room"
    SIDE = "Side"
    SLIP = "Slip"
    SPACE = "Space"
    STOP = "Stop"
    SUITE = "Suite"
    TRAILER = "Trailer"
    UNIT = "Unit"
    UPPER = "Upper"
    CHOICES: ClassVar[Any] = [
        (v, v)
        for v in (
            APARTMENT,
            BASEMENT,
            BUILDING,
            DEPARTMENT,
            FLOOR,
            FRONT,
            HANGER,
            KEY,
            LOBBY,
            LOT,
            LOWER,
            OFFICE,
            PENTHOUSE,
            PIER,
            REAR,
            ROOM,
            SIDE,
            SLIP,
            SPACE,
            STOP,
            SUITE,
            TRAILER,
            UNIT,
            UPPER,
        )
    ]
