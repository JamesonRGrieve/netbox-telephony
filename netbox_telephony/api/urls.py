# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING

from netbox.api.routers import NetBoxRouter

from ..urls import SLUGS
from .views import VIEWSETS

if TYPE_CHECKING:
    from django.db.models import Model
    from netbox.api.viewsets import NetBoxModelViewSet

app_name = "netbox_telephony"

router: NetBoxRouter = NetBoxRouter()
model: type[Model]
viewset: type[NetBoxModelViewSet]
for model, viewset in VIEWSETS.items():
    router.register(SLUGS[str(model._meta.model_name)], viewset)

urlpatterns = router.urls
