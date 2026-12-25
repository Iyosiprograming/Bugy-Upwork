from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class CategoryOut(ORMModel):
    id: str
    name: str
    slug: str
    description: str
    image_url: str | None = None
    sort_order: int
    is_active: bool
    product_count: int = 0


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    slug: str = Field(min_length=2, max_length=120, pattern=r"^[a-z0-9-]+$")
    description: str = Field(default="", max_length=1000)
    image_url: str | None = None
    sort_order: int = 0
    is_active: bool = True


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    image_url: str | None = None
    sort_order: int | None = None
    is_active: bool | None = None


class ProductImageOut(ORMModel):
    id: str
    url: str
    alt_text: str
    sort_order: int
    is_primary: bool


class ProductVariantOut(ORMModel):
    id: str
    product_id: str
    sku: str
    title: str
    color: str | None = None
    color_hex: str | None = None
    size: str | None = None
    price_cents: int
    stock_quantity: int
    low_stock_threshold: int
    image_url: str | None = None
    sort_order: int
    is_active: bool


class ProductVariantCreate(BaseModel):
    sku: str = Field(min_length=2, max_length=64)
    title: str = Field(min_length=1, max_length=120)
    color: str | None = Field(default=None, max_length=60)
    color_hex: str | None = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")
    size: str | None = Field(default=None, max_length=40)
    price_cents: int = Field(ge=0)
    stock_quantity: int = Field(default=0, ge=0)
    low_stock_threshold: int = Field(default=5, ge=0)
    image_url: str | None = None
    sort_order: int = 0
    is_active: bool = True


class ProductVariantUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    color: str | None = Field(default=None, max_length=60)
    color_hex: str | None = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")
    size: str | None = Field(default=None, max_length=40)
    price_cents: int | None = Field(default=None, ge=0)
    low_stock_threshold: int | None = Field(default=None, ge=0)
    image_url: str | None = None
    sort_order: int | None = None
    is_active: bool | None = None


class ProductCardOut(BaseModel):
    id: str
    name: str
    slug: str
    short_description: str
    brand: str
    category_id: str
    category_name: str
    category_slug: str
    base_price_cents: int
    compare_at_price_cents: int | None = None
    min_price_cents: int
    max_price_cents: int
    primary_image_url: str | None = None
    total_stock: int
    in_stock: bool
    is_featured: bool
    is_active: bool
    variant_count: int
    default_variant_id: str | None = None
    colors: list[str] = []


class ProductDetailOut(ORMModel):
    id: str
    category_id: str
    category_name: str
    category_slug: str
    name: str
    slug: str
    short_description: str
    description: str
    brand: str
    base_price_cents: int
    compare_at_price_cents: int | None = None
    material: str | None = None
    dimensions: str | None = None
    weight_grams: int | None = None
    is_featured: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime
    images: list[ProductImageOut] = []
    variants: list[ProductVariantOut] = []
    related_products: list[ProductCardOut] = []


class ProductCreate(BaseModel):
    category_id: str
    name: str = Field(min_length=2, max_length=180)
    slug: str = Field(min_length=2, max_length=200, pattern=r"^[a-z0-9-]+$")
    short_description: str = Field(default="", max_length=300)
    description: str = Field(default="")
    brand: str = Field(default="Kestrel Goods", max_length=100)
    base_price_cents: int = Field(ge=0)
    compare_at_price_cents: int | None = Field(default=None, ge=0)
    material: str | None = Field(default=None, max_length=120)
    dimensions: str | None = Field(default=None, max_length=120)
    weight_grams: int | None = Field(default=None, ge=0)
    is_featured: bool = False
    is_active: bool = True
    primary_image_url: str | None = None
    variants: list[ProductVariantCreate] = Field(default_factory=list)


class ProductUpdate(BaseModel):
    category_id: str | None = None
    name: str | None = Field(default=None, min_length=2, max_length=180)
    short_description: str | None = Field(default=None, max_length=300)
    description: str | None = None
    brand: str | None = Field(default=None, max_length=100)
    base_price_cents: int | None = Field(default=None, ge=0)
    compare_at_price_cents: int | None = Field(default=None, ge=0)
    material: str | None = Field(default=None, max_length=120)
    dimensions: str | None = Field(default=None, max_length=120)
    weight_grams: int | None = Field(default=None, ge=0)
    is_featured: bool | None = None
    is_active: bool | None = None
