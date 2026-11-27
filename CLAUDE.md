# netbox-telephony — Agent Operating Guide

AGPL-3.0 NetBox 4.6 plugin, the SoT for carrier accounts, SIP trunks, phone numbers, e911 addresses and PBX
extensions (Zephyrex card 437). Sibling plugins (`../netbox-surveillance`, `../netbox-meshcore`) set the
conventions; the Zephyrex SOP collective holds the cross-repo rules.

- **Standalone:** FKs only core NetBox (`tenancy.Tenant`, `virtualization.VirtualMachine`, `dcim.Site`); no
  `required_plugins`.
- **Secret policy:** no password or API key is ever a field. `*_ref` fields are OpenBao paths checked by
  `validate_openbao_ref`.
- **Typed columns only:** no JSON blobs, no config_context.
- **Generated layers:** forms, tables, views, URLs, serializers and viewsets are built from
  `forms.FORM_FIELDS`; adding a model means adding it to `models.MODELS`, `FORM_FIELDS`, `_OPTIONAL_FKS`,
  `filtersets.py`, `urls.SLUGS`, a migration and tests.
- **Migrations are hand-authored**; check with `makemigrations netbox_telephony --check --dry-run` on a dev
  NetBox.
- **Tests:** real DB, no mocks: `manage.py test netbox_telephony --keepdb`.
- **Gate:** `.githooks/pre-commit` (black + py_compile); enable with `git config core.hooksPath .githooks`.
- SPDX header on every source file.
