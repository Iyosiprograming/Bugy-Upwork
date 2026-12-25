from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.catalog import Category, Product, ProductVariant


def list_categories(db: Session, include_inactive: bool = False) -> list[tuple[Category, int]]:
    stmt = (
        select(Category, func.count(Product.id).label("product_count"))
        .outerjoin(
            Product,
            (Product.category_id == Category.id) & (Product.is_active.is_(True)),
        )
        .group_by(Category.id)
        .order_by(Category.sort_order.asc(), Category.name.asc())
    )
    if not include_inactive:
        stmt = stmt.where(Category.is_active.is_(True))
    return [(row[0], int(row[1])) for row in db.execute(stmt).all()]


def list_products(
    db: Session,
    *,
    search: str | None = None,
    category_slug: str | None = None,
    min_price_cents: int | None = None,
    max_price_cents: int | None = None,
    in_stock: bool | None = None,
    featured: bool | None = None,
    sort: str = "newest",
    page: int = 1,
    page_size: int = 12,
    include_inactive: bool = False,
) -> tuple[list[Product], int]:
    stmt = select(Product).options(
        joinedload(Product.category),
        selectinload(Product.variants),
        selectinload(Product.images),
    )
    count_stmt = select(func.count(Product.id))

    conditions = []
    if not include_inactive:
        conditions.append(Product.is_active.is_(True))

    if category_slug:
        stmt = stmt.join(Category, Category.id == Product.category_id)
        count_stmt = count_stmt.join(Category, Category.id == Product.category_id)
        conditions.append(Category.slug == category_slug)

    if search:
        term = f"%{search.strip()}%"
        conditions.append(
            or_(
                Product.name.ilike(term),
                Product.short_description.ilike(term),
                Product.description.ilike(term),
                Product.brand.ilike(term),
            )
        )

    if featured is not None:
        conditions.append(Product.is_featured.is_(featured))

    need_variant_join = (
        min_price_cents is not None or max_price_cents is not None or in_stock is True
    )
    if need_variant_join:
        stmt = stmt.join(ProductVariant, ProductVariant.product_id == Product.id)
        count_stmt = count_stmt.join(ProductVariant, ProductVariant.product_id == Product.id)
        conditions.append(ProductVariant.is_active.is_(True))
        if min_price_cents is not None:
            conditions.append(ProductVariant.price_cents >= min_price_cents)
        if max_price_cents is not None:
            conditions.append(ProductVariant.price_cents <= max_price_cents)
        if in_stock is True:
            conditions.append(ProductVariant.stock_quantity > 0)

    if conditions:
        stmt = stmt.where(*conditions)
        count_stmt = count_stmt.where(*conditions)

    total = int(db.execute(count_stmt).scalar_one())

    if sort == "price_asc":
        stmt = stmt.order_by(Product.base_price_cents.asc(), Product.id.asc())
    elif sort == "price_desc":
        stmt = stmt.order_by(Product.base_price_cents.desc(), Product.id.asc())
    elif sort == "name_asc":
        stmt = stmt.order_by(Product.name.asc(), Product.id.asc())
    elif sort == "featured":
        stmt = stmt.order_by(Product.is_featured.desc(), Product.created_at.desc(), Product.id.asc())
    else:
        stmt = stmt.order_by(Product.created_at.desc(), Product.id.asc())

    offset = (page - 1) * page_size
    if need_variant_join:
        items = list(db.execute(stmt.offset(offset).limit(page_size)).scalars().all())
    else:
        items = list(db.execute(stmt.offset(offset).limit(page_size)).scalars().unique().all())
    return items, total


def get_product_by_slug(db: Session, slug: str, include_inactive: bool = False) -> Product | None:
    stmt = (
        select(Product)
        .options(
            joinedload(Product.category),
            selectinload(Product.variants),
            selectinload(Product.images),
        )
        .where(Product.slug == slug)
    )
    if not include_inactive:
        stmt = stmt.where(Product.is_active.is_(True))
    return db.execute(stmt).scalars().first()


def get_product_by_id(db: Session, product_id: str) -> Product | None:
    stmt = (
        select(Product)
        .options(
            joinedload(Product.category),
            selectinload(Product.variants),
            selectinload(Product.images),
        )
        .where(Product.id == product_id)
    )
    return db.execute(stmt).scalars().first()


def get_related_products(db: Session, product: Product, limit: int = 4) -> list[Product]:
    stmt = (
        select(Product)
        .options(
            joinedload(Product.category),
            selectinload(Product.variants),
            selectinload(Product.images),
        )
        .where(
            Product.category_id == product.category_id,
            Product.id != product.id,
            Product.is_active.is_(True),
        )
        .order_by(Product.is_featured.desc(), Product.id.asc())
        .limit(limit)
    )
    return list(db.execute(stmt).scalars().unique().all())
