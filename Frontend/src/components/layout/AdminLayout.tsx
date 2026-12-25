import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  ArrowLeft,
  Boxes,
  Compass,
  FolderTree,
  LayoutDashboard,
  LogOut,
  Package,
  RotateCcw,
  ShoppingCart,
  Tag,
  Users,
} from "lucide-react";
import { useAuth } from "../../context/AuthContext";

const navItems = [
  { to: "/admin", label: "Overview", icon: LayoutDashboard, end: true },
  { to: "/admin/products", label: "Products", icon: Package },
  { to: "/admin/categories", label: "Categories", icon: FolderTree },
  { to: "/admin/inventory", label: "Inventory", icon: Boxes },
  { to: "/admin/orders", label: "Orders", icon: ShoppingCart },
  { to: "/admin/returns", label: "Returns", icon: RotateCcw },
  { to: "/admin/coupons", label: "Coupons", icon: Tag },
  { to: "/admin/customers", label: "Customers", icon: Users },
];

export function AdminLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="flex min-h-screen bg-sand-100">
      <aside className="hidden w-60 shrink-0 flex-col bg-forest-900 text-sand-100 lg:flex">
        <div className="flex h-16 items-center gap-2 border-b border-white/10 px-5 font-display text-base font-bold text-white">
          <Compass className="h-5 w-5 text-terracotta-500" />
          <span>Kestrel Admin</span>
        </div>
        <nav className="flex-1 space-y-1 p-3">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `flex items-center gap-2.5 rounded-xl px-3 py-2 text-sm font-medium transition ${
                  isActive
                    ? "bg-white/15 text-white"
                    : "text-sand-200/80 hover:bg-white/5 hover:text-white"
                }`
              }
            >
              <item.icon className="h-4 w-4" />
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="space-y-2 border-t border-white/10 p-4 text-xs">
          <p className="truncate font-semibold text-white">{user?.full_name}</p>
          <p className="truncate text-sand-200/70">{user?.email}</p>
          <div className="flex flex-col gap-1.5 pt-2">
            <Link to="/" className="inline-flex items-center gap-1.5 text-sand-200 hover:text-white">
              <ArrowLeft className="h-3.5 w-3.5" />
              Back to storefront
            </Link>
            <button
              type="button"
              onClick={() => logout().then(() => navigate("/"))}
              className="inline-flex items-center gap-1.5 text-left text-rose-300 hover:text-rose-200"
            >
              <LogOut className="h-3.5 w-3.5" />
              Sign out
            </button>
          </div>
        </div>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-stone-200 bg-white px-4 py-3 lg:px-8">
          <div className="flex items-center gap-3 overflow-x-auto lg:hidden">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  `whitespace-nowrap rounded-lg px-2.5 py-1.5 text-xs font-semibold ${
                    isActive ? "bg-forest-800 text-white" : "text-stone-600 hover:bg-sand-100"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </div>
          <div className="hidden text-sm text-stone-500 lg:block">
            Operations Console · Simulated Payment Environment
          </div>
          <Link to="/" className="shrink-0 text-xs font-semibold text-forest-800 hover:underline">
            View Store →
          </Link>
        </header>
        <main className="flex-1 p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
