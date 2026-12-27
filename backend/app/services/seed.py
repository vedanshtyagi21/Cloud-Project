"""Idempotent database setup for indexes and initial system records."""

from datetime import datetime, timezone

from pymongo.database import Database

from app.config import OS_IMAGES, SYSTEM_CONFIG


def initialize_database(database: Database) -> None:
    """Create indexes and insert initial records without replacing existing data."""
    database.users.create_index("email", unique=True)
    database.tenants.create_index("id", unique=True)
    database.hosts.create_index("id", unique=True)
    database.virtual_machines.create_index("id", unique=True)
    database.virtual_machines.create_index([("tenant_id", 1), ("status", 1)])
    database.events.create_index([("tenant_id", 1), ("timestamp", -1)])
    database.events.create_index([("vm_id", 1), ("timestamp", -1)])
    database.billing_records.create_index([("tenant_id", 1), ("period_end", -1)])

    now = datetime.now(timezone.utc)
    for host_number in range(1, SYSTEM_CONFIG["host_count"] + 1):
        host_id = f"host-{host_number:02d}"
        database.hosts.update_one(
            {"id": host_id},
            {
                "$setOnInsert": {
                    "id": host_id,
                    "name": f"Nimbus Host {host_number:02d}",
                    "physical_cpu_cores": SYSTEM_CONFIG[
                        "physical_cpu_cores_per_host"
                    ],
                    "vcpu_capacity": SYSTEM_CONFIG["vcpu_capacity_per_host"],
                    "ram_gb": SYSTEM_CONFIG["ram_gb_per_host"],
                    "status": "online",
                    "created_at": now,
                }
            },
            upsert=True,
        )

    database.configurations.update_one(
        {"id": "system"},
        {
            "$setOnInsert": {
                "id": "system",
                "parameters": SYSTEM_CONFIG,
                "os_images": list(OS_IMAGES),
                "created_at": now,
            }
        },
        upsert=True,
    )
