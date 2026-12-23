# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from netbox.plugins import PluginMenu, PluginMenuButton, PluginMenuItem

from .menuperms import guarded


def _item(model: str, label: str) -> PluginMenuItem:
    return PluginMenuItem(
        link=f"plugins:netbox_telephony:{model}_list",
        link_text=label,
        buttons=[PluginMenuButton(f"plugins:netbox_telephony:{model}_add", "Add", "mdi mdi-plus-thick")],
    )


menu: PluginMenu = PluginMenu(
    label="Telephony",
    groups=(
        (
            "Carrier",
            (
                _item("carrieraccount", "Carrier accounts"),
                _item("siptrunk", "SIP trunks"),
                _item("phonenumber", "Phone numbers"),
                _item("e911address", "E911 addresses"),
            ),
        ),
        ("PBX", (_item("extension", "Extensions"),)),
    ),
    icon_class="mdi mdi-phone-classic",
)
menu = guarded(menu)
