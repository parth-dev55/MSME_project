import uuid
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.business_member import BusinessMember


class BusinessRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_business(self, business_id: uuid.UUID) -> Business | None:
        return self.db.get(Business, business_id)

    def get_membership(self, business_id: uuid.UUID, user_id: uuid.UUID) -> BusinessMember | None:
        stmt = select(BusinessMember).where(
            BusinessMember.business_id == business_id,
            BusinessMember.user_id == user_id,
        )
        return self.db.scalar(stmt)

    def list_for_user(self, user_id: uuid.UUID, page: int, size: int) -> tuple[list[Business], int]:
        base = (
            select(Business)
            .join(BusinessMember, BusinessMember.business_id == Business.id)
            .where(BusinessMember.user_id == user_id)
            .order_by(Business.created_at.asc())
        )
        total = self.db.scalar(
            select(func.count()).select_from(base.subquery())
        ) or 0
        items = list(self.db.scalars(base.offset(page * size).limit(size)))
        return items, total

    def list_demo_businesses(self) -> list[Business]:
        stmt = select(Business).where(Business.is_demo.is_(True)).order_by(Business.created_at.asc())
        return list(self.db.scalars(stmt))

    def create_business(self, business: Business, owner_id: uuid.UUID) -> Business:
        self.db.add(business)
        self.db.flush()
        member = BusinessMember(business_id=business.id, user_id=owner_id, role="OWNER")
        self.db.add(member)
        self.db.flush()
        return business
