from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.catalog import CategoryOut, ProductCardOut, ProductDetailOut
from app.schemas.common import PaginatedResponse
from app.services import catalog_service

router = APIRouter(tags=["Catalog"])


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return catalog_service.get_categories(db, include_inactive=False)


@router.get("/products", response_model=PaginatedResponse[ProductCardOut])
def list_products(
    search: str | None = Query(default=None, max_length=120),
    category: str | None = Query(default=None, max_length=120),
    min_price_cents: int | None = Query(default=None, ge=0),
    max_price_cents: int | None = Query(default=None, ge=0),
    in_stock: bool | None = Query(default=None),
    featured: bool | None = Query(default=None),
    sort: Literal["newest", "price_asc", "price_desc", "name_asc", "featured"] = "newest",
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=60),
    db: Session = Depends(get_db),
):
    return catalog_service.get_products_page(
        db,
        search=search,
        category_slug=category,
        min_price_cents=min_price_cents,
        max_price_cents=max_price_cents,
        in_stock=in_stock,
        featured=featured,
        sort=sort,
        page=page,
        page_size=page_size,
        include_inactive=False,
    )


@router.get("/products/{slug}", response_model=ProductDetailOut)
def get_product(slug: str, db: Session = Depends(get_db)):
    return catalog_service.get_product_detail_by_slug(db, slug, include_inactive=False)
