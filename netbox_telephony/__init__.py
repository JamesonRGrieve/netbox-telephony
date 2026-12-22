# SPDX-License-Identifier: AGPL-3.0-or-later
"""netbox-telephony: NetBox as the source of truth for business telephony: carrier accounts, the
SIP trunks a PBX registers as, phone numbers (which business each answers for and where its calls
go), e911 addresses, and PBX extensions.

The PBX itself is a native ``virtualization.VirtualMachine``; businesses are native tenants. The
``voipms`` OpenTofu provider realizes the carrier side, the ``freepbx`` provider the PBX side.

**Core FKs only.** The OpenBao-reference validator is netbox-services' (N8, card 593), so
``required_plugins`` names ``netbox_services``.

**Secret policy (load-bearing):** no password or API key is ever a field here. ``*_ref`` fields
are OpenBao KV path references, validated by :func:`validate_openbao_ref`.
"""

from __future__ import annotations

from netbox.plugins import PluginConfig

__version__ = "0.0.1"


class NetBoxTelephonyConfig(PluginConfig):
    name = "netbox_telephony"
    verbose_name = "NetBox Telephony"
    description = "SoT for carrier accounts, SIP trunks, phone numbers, e911 and PBX extensions"
    version = __version__
    author = "Jameson"
    base_url = "telephony"
    min_version = "4.6.0"
    max_version = "4.7.99"
    required_plugins: tuple[str, ...] = ("netbox_services",)


config = NetBoxTelephonyConfig
