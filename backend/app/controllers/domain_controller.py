from fastapi import HTTPException
from app.services.db.base import DatabaseService
from app.models.domain import DomainCreate, DomainUpdate, DomainResponse


async def list_domains(db: DatabaseService) -> list[DomainResponse]:
    rows = await db.fetchall("""
        SELECT d.*,
               COUNT(l.id) as lesson_count
        FROM domains d
        LEFT JOIN lessons l ON l.domain_id = d.id
        GROUP BY d.id
        ORDER BY d.sort_order ASC, d.name ASC
    """)
    return [DomainResponse(**r) for r in rows]


async def get_domain(domain_id: int, db: DatabaseService) -> DomainResponse:
    row = await db.fetchone(
        "SELECT * FROM domains WHERE id = ?", (domain_id,)
    )
    if not row:
        raise HTTPException(status_code=404, detail="Domain not found")
    return DomainResponse(**row)


async def create_domain(data: DomainCreate, db: DatabaseService) -> DomainResponse:
    try:
        cursor = await db.execute(
            "INSERT INTO domains (name, description, sort_order) VALUES (?, ?, ?)",
            (data.name, data.description, data.sort_order),
        )
        return await get_domain(cursor.lastrowid, db)
    except Exception as e:
        if "UNIQUE" in str(e):
            raise HTTPException(status_code=409, detail="Domain name already exists")
        raise


async def update_domain(
    domain_id: int, data: DomainUpdate, db: DatabaseService
) -> DomainResponse:
    existing = await get_domain(domain_id, db)
    updated = existing.model_dump()
    patch = data.model_dump(exclude_unset=True)
    updated.update(patch)

    await db.execute(
        "UPDATE domains SET name=?, description=?, sort_order=? WHERE id=?",
        (updated["name"], updated["description"], updated["sort_order"], domain_id),
    )
    return await get_domain(domain_id, db)


async def delete_domain(domain_id: int, db: DatabaseService) -> dict:
    await get_domain(domain_id, db)
    await db.execute("DELETE FROM domains WHERE id = ?", (domain_id,))
    return {"deleted": True}