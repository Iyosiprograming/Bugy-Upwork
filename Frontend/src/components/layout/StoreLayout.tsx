import { useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { Compass, Menu, Search, ShieldCheck, ShoppingBag, User, X } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { useCart } from "../../context/CartContext";
import { CartDrawer } from "../cart/CartDrawer";

export function StoreLayout() {
  const { user, isAuthenticated, isAdmin, logout } = useAuth();
  const { cart, setDrawerOpen } = useCart();
  const navigate = useNavigate();
  const [searchText, setSearchText] = useState("");
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    const q = searchText.trim();
    navigate(q ? `/products?search=${encodeURIComponent(q)}` : "/products");
    setMobileMenuOpen(false);
  };

  const navLinkCls = ({ isActive }: { isActive: boolean }) =>
    `text-sm font-medium transition ${
      isActive ? "text-forest-800 font-semibold" : "text-stone-600 hover:text-stone-900"
    }`;

  return (
    <div className="flex min-h-screen flex-col">
      <div className="bg-forest-900 px-4 py-1.5 text-center text-xs font-medium text-sand-100">
        Free standard shipping on orders over $75 · Local demo environment with simulated payments
      </div>

      <header className="sticky top-0 z-40 border-b border-stone-200/80 bg-sand-50/95 backdrop-blur">
        <div className="container-page flex h-16 items-center justify-between gap-4">
          <div className="flex items-center gap-7">
            <Link to="/" className="flex items-center gap-2 font-display text-lg font-extrabold tracking-tight text-forest-900">
              <Compass className="h-5 w-5 text-terracotta-500" />
              <span>Kestrel Goods</span>
            </Link>
            <nav className="hidden items-center gap-5 md:flex">
              <NavLink to="/products" className={navLinkCls}>Shop All</NavLink>
              <NavLink to="/products?category=bags-packs" className="text-sm font-medium text-stone-600 hover:text-stone-900">Bags</NavLink>
              <NavLink to="/products?category=workspace-tech" className="text-sm font-medium text-stone-600 hover:text-stone-900">Workspace</NavLink>
              <NavLink to="/products?category=drinkware" className="text-sm font-medium text-stone-600 hover:text-stone-900">Drinkware</NavLink>
              <NavLink to="/products?category=outdoor-camp" className="text-sm font-medium text-stone-600 hover:text-stone-900">Outdoor</NavLink>
            </nav>
          </div>

          <form onSubmit={handleSearch} className="hidden max-w-xs flex-1 lg:flex">
            <div className="relative w-full">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-stone-400" />
              <input
                type="search"
                value={searchText}
                onChange={(e) => setSearchText(e.target.value)}
                placeholder="Search packs, keyboards, flasks..."
                className="w-full rounded-full border border-stone-300 bg-white py-1.5 pl-9 pr-4 text-sm text-stone-900 placeholder:text-stone-400 focus:border-forest-700 focus:outline-none"
              />
            </div>
          </form>

          <div className="flex items-center gap-2 sm:gap-3">
            {isAdmin && (
              <Link
                to="/admin"
                className="hidden items-center gap-1.5 rounded-full border border-forest-700/20 bg-forest-800/5 px-3 py-1.5 text-xs font-semibold text-forest-800 hover:bg-forest-800/10 sm:inline-flex"
              >
                <ShieldCheck className="h-3.5 w-3.5" />
                Admin
              </Link>
            )}

            {isAuthenticated ? (
              <div className="hidden items-center gap-3 sm:flex">
                <Link
                  to="/account/orders"
                  className="inline-flex items-center gap-1.5 text-sm font-medium text-stone-700 hover:text-forest-800"
                >
                  <User className="h-4 w-4" />
                  <span className="max-w-[120px] truncate">{user?.full_name.split(" ")[0]}</span>
                </Link>
                <button
                  type="button"
                  onClick={() => logout().then(() => navigate("/"))}
                  className="text-xs font-semibold text-stone-500 hover:text-stone-900"
                >
                  Sign out
                </button>
              </div>
            ) : (
              <Link
                to="/login"
                className="hidden text-sm font-semibold text-stone-700 hover:text-forest-800 sm:inline-flex"
              >
                Sign in
              </Link>
            )}

            <button
              type="button"
              onClick={() => setDrawerOpen(true)}
              className="relative inline-flex items-center gap-1.5 rounded-full border border-stone-300 bg-white px-3 py-1.5 text-sm font-semibold text-stone-800 hover:bg-sand-100"
              aria-label="Open shopping cart"
              data-testid="header-cart-button"
            >
              <ShoppingBag className="h-4 w-4" />
              <span data-testid="header-cart-count">{cart?.item_count ?? 0}</span>
            </button>

            <button
              type="button"
              onClick={() => setMobileMenuOpen((v) => !v)}
              className="rounded-lg p-2 text-stone-700 hover:bg-sand-100 md:hidden"
              aria-label="Toggle navigation menu"
            >
              {mobileMenuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </button>
          </div>
        </div>

        {mobileMenuOpen && (
          <div className="border-t border-stone-200 bg-white px-4 py-4 md:hidden">
            <form onSubmit={handleSearch} className="mb-4">
              <div className="relative">
                <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-stone-400" />
                <input
                  type="search"
                  value={searchText}
                  onChange={(e) => setSearchText(e.target.value)}
                  placeholder="Search catalog..."
                  className="input-field pl-9"
                />
              </div>
            </form>
            <div className="flex flex-col gap-3 text-sm font-medium text-stone-700">
              <Link to="/products" onClick={() => setMobileMenuOpen(false)}>Shop All</Link>
              <Link to="/products?category=bags-packs" onClick={() => setMobileMenuOpen(false)}>Bags & Packs</Link>
              <Link to="/products?category=workspace-tech" onClick={() => setMobileMenuOpen(false)}>Workspace & Tech</Link>
              <Link to="/products?category=drinkware" onClick={() => setMobileMenuOpen(false)}>Drinkware</Link>
              <Link to="/cart" onClick={() => setMobileMenuOpen(false)}>Cart ({cart?.item_count ?? 0})</Link>
              {isAuthenticated ? (
                <>
                  <Link to="/account/orders" onClick={() => setMobileMenuOpen(false)}>My Orders</Link>
                  <Link to="/account/profile" onClick={() => setMobileMenuOpen(false)}>Profile & Addresses</Link>
                  {isAdmin && <Link to="/admin" onClick={() => setMobileMenuOpen(false)}>Admin Dashboard</Link>}
                  <button
                    type="button"
                    className="text-left text-red-700"
                    onClick={() => {
                      setMobileMenuOpen(false);
                      logout().then(() => navigate("/"));
                    }}
                  >
                    Sign out
                  </button>
                </>
              ) : (
                <Link to="/login" onClick={() => setMobileMenuOpen(false)}>Sign in / Register</Link>
              )}
            </div>
          </div>
        )}
      </header>

      <main className="flex-1">
        <Outlet />
      </main>

      <footer className="mt-20 border-t border-stone-200 bg-forest-900 text-sand-100">
        <div className="container-page grid gap-10 py-14 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <div className="flex items-center gap-2 font-display text-lg font-extrabold text-white">
              <Compass className="h-5 w-5 text-terracotta-500" />
              Kestrel Goods
            </div>
            <p className="mt-3 text-sm leading-relaxed text-sand-200/80">
              Thoughtfully engineered carry, workspace, and outdoor tools. Running in local
              development mode with synthetic catalog data and simulated payments.
            </p>
          </div>
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-sand-300">Shop</h4>
            <ul className="mt-3 space-y-2 text-sm text-sand-200/85">
              <li><Link to="/products?category=bags-packs" className="hover:text-white">Bags & Packs</Link></li>
              <li><Link to="/products?category=workspace-tech" className="hover:text-white">Workspace & Tech</Link></li>
              <li><Link to="/products?category=drinkware" className="hover:text-white">Drinkware</Link></li>
              <li><Link to="/products?category=outdoor-camp" className="hover:text-white">Outdoor & Camp</Link></li>
            </ul>
          </div>
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-sand-300">Account</h4>
            <ul className="mt-3 space-y-2 text-sm text-sand-200/85">
              <li><Link to="/account/orders" className="hover:text-white">Order History</Link></li>
              <li><Link to="/account/profile" className="hover:text-white">Profile Settings</Link></li>
              <li><Link to="/account/addresses" className="hover:text-white">Shipping Addresses</Link></li>
              <li><Link to="/cart" className="hover:text-white">Shopping Cart</Link></li>
            </ul>
          </div>
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-sand-300">Sample Promos</h4>
            <ul className="mt-3 space-y-1.5 text-sm text-sand-200/85">
              <li><code className="rounded bg-white/10 px-1.5 py-0.5 text-xs">WELCOME10</code> — 10% off $40+</li>
              <li><code className="rounded bg-white/10 px-1.5 py-0.5 text-xs">SAVE20</code> — 20% off $100+</li>
              <li><code className="rounded bg-white/10 px-1.5 py-0.5 text-xs">FREESHIP</code> — Free shipping $50+</li>
            </ul>
          </div>
        </div>
        <div className="border-t border-white/10 py-4 text-center text-xs text-sand-200/60">
          © {new Date().getFullYear()} Kestrel Goods — Local Engineering Challenge Environment. No real transactions occur.
        </div>
      </footer>

      <CartDrawer />
    </div>
  );
}
