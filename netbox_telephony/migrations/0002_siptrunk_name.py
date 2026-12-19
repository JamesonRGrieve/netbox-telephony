# SPDX-License-Identifier: AGPL-3.0-or-later
from django.db import migrations


class Migration(migrations.Migration):
    dependencies = (("netbox_telephony", "0001_initial"),)

    operations = (
        migrations.AlterModelOptions(
            name="siptrunk",
            options={"ordering": ["account", "username"], "verbose_name": "SIP trunk"},
        ),
    )
