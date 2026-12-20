# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING

from django.db import migrations

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation


class Migration(migrations.Migration):
    dependencies: list[tuple[str, str]] = [("netbox_telephony", "0001_initial"),]

    operations: list[Operation] = [
        migrations.AlterModelOptions(
            name="siptrunk",
            options={"ordering": ["account", "username"], "verbose_name": "SIP trunk"},
        ),
    ]
