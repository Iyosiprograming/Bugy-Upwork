import math

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import ConflictError, NotFoundError
from app.models.catalog import Category, Product, ProductImage, ProductVariant
from app.models.inventory import InventoryMovement
from app.repositories import catalog_repo
from app.schemas.catalog import (
    CategoryCreate,
    CategoryOut,
    CategoryUpdate,
    ProductCardOut,
    ProductCreate,
    ProductDetailOut,
    ProductImageOut,
    ProductUpdate,
    ProductVariantCreate,
    ProductVariantOut,
    ProductVariantUpdate,
)
from app.schemas.common import PaginatedResponse


def _primary_image_url(product: Product) -> str | None:
    if product.images:
        primaries = [img for img in product.images if img.is_primary]
        if primaries:
            return primaries[0].url
        return product.images[0].url
    for v in product.variants:
        if v.image_url:
            return v.image_url
    return None


def to_product_card(product: Product) -> ProductCardOut:
    active_variants = [v for v in product.variants if v.is_active]
    prices = [v.price_cents for v in active_variants] or [product.base_price_cents]
    total_stock = sum(v.stock_quantity for v in active_variants)
    colors = []
    for v in active_variants:
        if v.color and v.color not in colors:
            colors.append(v.color)

    default_variant = next((v for v in active_variants if v.stock_quantity > 0), None)
    if not default_variant and active_variants:
        default_variant = active_variants[0]

    return ProductCardOut(
        id=product.id,
        name=product.name,
        slug=product.slug,
        short_description=product.short_description,
        brand=product.brand,
        category_id=product.category_id,
        category_name=product.category.name if product.category else "",
        category_slug=product.category.slug if product.category else "",
        base_price_cents=product.base_price_cents,
        compare_at_price_cents=product.compare_at_price_cents,
        min_price_cents=min(prices),
        max_price_cents=max(prices),
        primary_image_url=_primary_image_url(product),
        total_stock=total_stock,
        in_stock=total_stock > 0,
        is_featured=product.is_featured,
        is_active=product.is_active,
        variant_count=len(active_variants),
        default_variant_id=default_variant.id if default_variant else None,
        colors=colors,
    )


def get_categories(db: Session, include_inactive: bool = False) -> list[CategoryOut]:
    rows = catalog_repo.list_categories(db, include_inactive=include_inactive)
    return [
        CategoryOut(
            id=cat.id,
            name=cat.name,
            slug=cat.slug,
            description=cat.description,
            image_url=cat.image_url,
            sort_order=cat.sort_order,
            is_active=cat.is_active,
            product_count=count,
        )
        for cat, count in rows
    ]


def get_products_page(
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
) -> PaginatedResponse[ProductCardOut]:
    products, total = catalog_repo.list_products(
        db,
        search=search,
        category_slug=category_slug,
        min_price_cents=min_price_cents,
        max_price_cents=max_price_cents,
        in_stock=in_stock,
        featured=featured,
        sort=sort,
        page=page,
        page_size=page_size,
        include_inactive=include_inactive,
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 1
    return PaginatedResponse(
        items=[to_product_card(p) for p in products],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


def get_product_detail_by_slug(db: Session, slug: str, include_inactive: bool = False) -> ProductDetailOut:
    product = catalog_repo.get_product_by_slug(db, slug, include_inactive=include_inactive)
    if not product:
        raise NotFoundError("Product not found", code="product_not_found")
    related = catalog_repo.get_related_products(db, product, limit=4)
    return ProductDetailOut(
        id=product.id,
        category_id=product.category_id,
        category_name=product.category.name if product.category else "",
        category_slug=product.category.slug if product.category else "",
        name=product.name,
        slug=product.slug,
        short_description=product.short_description,
        description=product.description,
        brand=product.brand,
        base_price_cents=product.base_price_cents,
        compare_at_price_cents=product.compare_at_price_cents,
        material=product.material,
        dimensions=product.dimensions,
        weight_grams=product.weight_grams,
        is_featured=product.is_featured,
        is_active=product.is_active,
        created_at=product.created_at,
        updated_at=product.updated_at,
        images=[ProductImageOut.model_validate(img) for img in product.images],
        variants=[
            ProductVariantOut.model_validate(v)
            for v in product.variants
            if include_inactive or v.is_active
        ],
        related_products=[to_product_card(r) for r in related],
    )


def create_category(db: Session, payload: CategoryCreate) -> CategoryOut:
    existing = db.execute(
        select(Category).where((Category.slug == payload.slug) | (Category.name == payload.name))
    ).scalars().first()
    if existing:
        raise ConflictError("A category with that name or slug already exists.")
    cat = Category(**payload.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return CategoryOut(**payload.model_dump(), id=cat.id, product_count=0)


def update_category(db: Session, category_id: str, payload: CategoryUpdate) -> CategoryOut:
    cat = db.get(Category, category_id)
    if not cat:
        raise NotFoundError("Category not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(cat, field, value)
    db.commit()
    db.refresh(cat)
    return CategoryOut(
        id=cat.id,
        name=cat.name,
        slug=cat.slug,
        description=cat.description,
        image_url=cat.image_url,
        sort_order=cat.sort_order,
        is_active=cat.is_active,
        product_count=len(cat.products),
    )


def create_product(db: Session, payload: ProductCreate, actor_user_id: str | None = None) -> ProductDetailOut:
    category = db.get(Category, payload.category_id)
    if not category:
        raise NotFoundError("Category not found")
    existing = db.execute(select(Product).where(Product.slug == payload.slug)).scalars().first()
    if existing:
        raise ConflictError("A product with that slug already exists.")

    product = Product(
        category_id=payload.category_id,
        name=payload.name.strip(),
        slug=payload.slug.strip(),
        short_description=payload.short_description,
        description=payload.description,
        brand=payload.brand,
        base_price_cents=payload.base_price_cents,
        compare_at_price_cents=payload.compare_at_price_cents,
        material=payload.material,
        dimensions=payload.dimensions,
        weight_grams=payload.weight_grams,
        is_featured=payload.is_featured,
        is_active=payload.is_active,
    )
    db.add(product)
    db.flush()

    if payload.primary_image_url:
        db.add(
            ProductImage(
                product_id=product.id,
                url=payload.primary_image_url,
                alt_text=product.name,
                sort_order=0,
                is_primary=True,
            )
        )

    for idx, v_data in enumerate(payload.variants):
        dup = db.execute(select(ProductVariant).where(ProductVariant.sku == v_data.sku)).scalars().first()
        if dup:
            raise ConflictError(f"SKU '{v_data.sku}' already exists.")
        variant = ProductVariant(
            product_id=product.id,
            sku=v_data.sku.strip().upper(),
            title=v_data.title.strip(),
            color=v_data.color,
            color_hex=v_data.color_hex,
            size=v_data.size,
            price_cents=v_data.price_cents,
            stock_quantity=v_data.stock_quantity,
            low_stock_threshold=v_data.low_stock_threshold,
            image_url=v_data.image_url or payload.primary_image_url,
            sort_order=v_data.sort_order or idx,
            is_active=v_data.is_active,
        )
        db.add(variant)
        db.flush()
        if v_data.stock_quantity > 0:
            db.add(
                InventoryMovement(
                    variant_id=variant.id,
                    delta=v_data.stock_quantity,
                    quantity_before=0,
                    quantity_after=v_data.stock_quantity,
                    reason="restock_delivery",
                    reference_type="product_create",
                    reference_id=product.id,
                    actor_user_id=actor_user_id,
                    note="Initial stock on product creation",
                )
            )

    db.commit()
    return get_product_detail_by_slug(db, product.slug, include_inactive=True)


def update_product(db: Session, product_id: str, payload: ProductUpdate) -> ProductDetailOut:
    product = catalog_repo.get_product_by_id(db, product_id)
    if not product:
        raise NotFoundError("Product not found")
    updates = payload.model_dump(exclude_unset=True)
    if "category_id" in updates and updates["category_id"] is not None:
        if not db.get(Category, updates["category_id"]):
            raise NotFoundError("Category not found")
    for field, value in updates.items():
        setattr(product, field, value)
    db.commit()
    return get_product_detail_by_slug(db, product.slug, include_inactive=True)


def add_variant(
    db: Session, product_id: str, payload: ProductVariantCreate, actor_user_id: str | None = None
) -> ProductVariantOut:
    product = db.get(Product, product_id)
    if not product:
        raise NotFoundError("Product not found")
    sku = payload.sku.strip().upper()
    dup = db.execute(select(ProductVariant).where(ProductVariant.sku == sku)).scalars().first()
    if dup:
        raise ConflictError(f"SKU '{sku}' already exists.")
    variant = ProductVariant(
        product_id=product.id,
        sku=sku,
        title=payload.title.strip(),
        color=payload.color,
        color_hex=payload.color_hex,
        size=payload.size,
        price_cents=payload.price_cents,
        stock_quantity=payload.stock_quantity,
        low_stock_threshold=payload.low_stock_threshold,
        image_url=payload.image_url,
        sort_order=payload.sort_order,
        is_active=payload.is_active,
    )
    db.add(variant)
    db.flush()
    if payload.stock_quantity > 0:
        db.add(
            InventoryMovement(
                variant_id=variant.id,
                delta=payload.stock_quantity,
                quantity_before=0,
                quantity_after=payload.stock_quantity,
                reason="restock_delivery",
                reference_type="variant_create",
                reference_id=variant.id,
                actor_user_id=actor_user_id,
                note="Initial stock on variant creation",
            )
        )
    db.commit()
    db.refresh(variant)
    return ProductVariantOut.model_validate(variant)


def update_variant(db: Session, variant_id: str, payload: ProductVariantUpdate) -> ProductVariantOut:
    variant = db.get(ProductVariant, variant_id)
    if not variant:
        raise NotFoundError("Variant not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(variant, field, value)
    db.commit()
    db.refresh(variant)
    return ProductVariantOut.model_validate(variant)
