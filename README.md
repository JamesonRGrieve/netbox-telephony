<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# netbox-telephony

A NetBox 4.6 and 4.7 plugin that makes NetBox the source of truth for business telephony.

| Model | What it holds |
|---|---|
| Carrier account | An account at a SIP carrier (VoIP.ms), its owner tenant, the carrier's account id, and the OpenBao path of its API credential. |
| SIP trunk | A carrier sub-account a PBX registers as: the PBX (a virtual machine), auth, codecs, DTMF, NAT, routes, and the OpenBao path of its password. |
| Phone number | A DID: the business (tenant) it answers for, the trunk the carrier sends it down, its e911 address, and the extension its calls ring. |
| E911 address | A civic address registered for emergency calls, optionally tied to a site. |
| Extension | An extension on a PBX (a desk phone, a softphone), the number its outgoing calls show, and the OpenBao path of its password. |

The PBX is a native virtual machine and businesses are native tenants. The `voipms` OpenTofu provider
realizes the carrier side; the `freepbx` provider realizes the PBX side.

No password or API key is ever a field. `*_ref` fields hold OpenBao KV paths.

## Install

Build a wheel (`uv build --wheel`), install it into NetBox's venv, add `netbox_telephony` to `PLUGINS`,
then `manage.py migrate netbox_telephony` and restart NetBox.

## Tests

Against a real database: `manage.py test netbox_telephony --keepdb`.

## License

AGPL-3.0-or-later.
