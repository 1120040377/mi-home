"""MIoT Spec manager for fetching and caching device specifications."""

import json
import logging
from datetime import datetime, timedelta

import httpx
from sqlmodel.ext.asyncio.session import AsyncSession

from app.config import settings
from app.db.repository import SpecRepository
from app.models.db import MiotSpecCache
from app.core.miot_i18n import translate, translate_unit
from app.models.miot import (
    DeviceSpec,
    MiotAction,
    MiotEnumValue,
    MiotProperty,
    MiotService,
    MiotValueRange,
)

logger = logging.getLogger(__name__)

MIOT_SPEC_BASE = "https://miot-spec.org/miot-spec-v2"
HTTP_TIMEOUT = 30.0


class SpecManager:
    """Manages MIoT device specifications with multi-level caching.

    Cache layers:
    1. In-memory dict (fastest, lost on restart)
    2. Database MiotSpecCache table (survives restarts, has TTL)
    3. Remote miot-spec.org (source of truth)
    """

    def __init__(self) -> None:
        self._memory_cache: dict[str, DeviceSpec] = {}
        self._instances_cache: list[dict] | None = None
        self._instances_fetched_at: datetime | None = None

    async def get_spec(
        self, model: str, session: AsyncSession | None = None
    ) -> DeviceSpec | None:
        """Get the MIoT spec for a device model.

        Args:
            model: Device model string, e.g. "yeelink.light.strip2".
            session: Optional database session for DB cache lookup.

        Returns:
            DeviceSpec if found, None otherwise.
        """
        # 1. Check memory cache
        if model in self._memory_cache:
            logger.debug("Memory cache hit for model '%s'", model)
            return self._memory_cache[model]

        # 2. Check database cache
        if session is not None:
            try:
                repo = SpecRepository(session)
                if await repo.is_fresh(model):
                    cached = await repo.get_by_model(model)
                    if cached:
                        logger.debug("DB cache hit for model '%s'", model)
                        spec = DeviceSpec.model_validate_json(cached.spec_json)
                        self._memory_cache[model] = spec
                        return spec
            except Exception as e:
                logger.warning("DB cache lookup failed for '%s': %s", model, e)

        # 3. Fetch from miot-spec.org
        logger.info("Fetching spec from miot-spec.org for model '%s'", model)
        urn = await self._fetch_urn(model)
        if not urn:
            logger.warning("No URN found for model '%s'", model)
            return None

        raw = await self._fetch_spec(urn)
        if not raw:
            logger.warning("Failed to fetch spec for URN '%s'", urn)
            return None

        # 4. Parse and cache
        spec = self._parse_spec(raw)
        self._memory_cache[model] = spec

        # Save to DB cache
        if session is not None:
            try:
                repo = SpecRepository(session)
                now = datetime.now()
                ttl = timedelta(hours=settings.miot_spec_cache_hours)
                cache_entry = MiotSpecCache(
                    model=model,
                    urn=urn,
                    spec_json=spec.model_dump_json(),
                    fetched_at=now,
                    expires_at=now + ttl,
                )
                # Use merge semantics: delete old then insert, or just add
                existing = await repo.get_by_model(model)
                if existing:
                    existing.urn = urn
                    existing.spec_json = spec.model_dump_json()
                    existing.fetched_at = now
                    existing.expires_at = now + ttl
                    await repo.save(existing)
                else:
                    await repo.save(cache_entry)
                logger.debug("Saved spec to DB cache for model '%s'", model)
            except Exception as e:
                logger.warning("Failed to save spec to DB cache: %s", e)

        return spec

    async def _fetch_instances(self) -> list[dict]:
        """Fetch and cache the instances list from miot-spec.org."""
        # Return cached instances if fresh (reuse for 1 hour)
        if (
            self._instances_cache is not None
            and self._instances_fetched_at is not None
            and (datetime.now() - self._instances_fetched_at).total_seconds() < 3600
        ):
            return self._instances_cache

        url = f"{MIOT_SPEC_BASE}/instances?status=all"
        try:
            async with httpx.AsyncClient(timeout=HTTP_TIMEOUT) as client:
                resp = await client.get(url)
                resp.raise_for_status()
                data = resp.json()
                instances = data.get("instances", [])
                self._instances_cache = instances
                self._instances_fetched_at = datetime.now()
                logger.info(
                    "Fetched %d instances from miot-spec.org", len(instances)
                )
                return instances
        except Exception as e:
            logger.error("Failed to fetch instances from miot-spec.org: %s", e)
            # Return stale cache if available
            if self._instances_cache is not None:
                return self._instances_cache
            return []

    async def _fetch_urn(self, model: str) -> str | None:
        """Find the URN for a device model from the instances list."""
        instances = await self._fetch_instances()
        for inst in instances:
            if inst.get("model") == model:
                return inst.get("type")
        return None

    async def _fetch_spec(self, urn: str) -> dict | None:
        """Fetch the full spec JSON for a given URN."""
        url = f"{MIOT_SPEC_BASE}/instance"
        try:
            async with httpx.AsyncClient(timeout=HTTP_TIMEOUT) as client:
                resp = await client.get(url, params={"type": urn})
                resp.raise_for_status()
                return resp.json()
        except Exception as e:
            logger.error("Failed to fetch spec for URN '%s': %s", urn, e)
            return None

    def _parse_spec(self, raw: dict) -> DeviceSpec:
        """Parse raw spec JSON into a DeviceSpec domain model.

        Applies Chinese translations to all description fields while
        preserving the original English in description_en.
        """
        services = []
        for svc_raw in raw.get("services", []):
            properties = []
            for prop_raw in svc_raw.get("properties", []):
                value_range = None
                vr = prop_raw.get("value-range")
                if vr and isinstance(vr, list) and len(vr) >= 3:
                    value_range = MiotValueRange(
                        min=vr[0], max=vr[1], step=vr[2]
                    )

                value_list = None
                vl = prop_raw.get("value-list")
                if vl and isinstance(vl, list):
                    value_list = [
                        MiotEnumValue(
                            value=item.get("value", 0),
                            description=translate(item.get("description", "")),
                            description_en=item.get("description", ""),
                        )
                        for item in vl
                    ]

                prop_desc = prop_raw.get("description", "")
                properties.append(
                    MiotProperty(
                        iid=prop_raw.get("iid", 0),
                        description=translate(prop_desc),
                        description_en=prop_desc,
                        format=prop_raw.get("format", ""),
                        access=prop_raw.get("access", []),
                        value_range=value_range,
                        value_list=value_list,
                        unit=translate_unit(prop_raw.get("unit", "")),
                    )
                )

            actions = []
            for act_raw in svc_raw.get("actions", []):
                act_desc = act_raw.get("description", "")
                actions.append(
                    MiotAction(
                        iid=act_raw.get("iid", 0),
                        description=translate(act_desc),
                        description_en=act_desc,
                        in_params=act_raw.get("in", []),
                        out_params=act_raw.get("out", []),
                    )
                )

            svc_desc = svc_raw.get("description", "")
            services.append(
                MiotService(
                    iid=svc_raw.get("iid", 0),
                    type=svc_raw.get("type", ""),
                    description=translate(svc_desc),
                    description_en=svc_desc,
                    properties=properties,
                    actions=actions,
                )
            )

        dev_desc = raw.get("description", "")
        return DeviceSpec(
            type=raw.get("type", ""),
            description=translate(dev_desc),
            description_en=dev_desc,
            services=services,
        )


# Global singleton
spec_manager = SpecManager()
