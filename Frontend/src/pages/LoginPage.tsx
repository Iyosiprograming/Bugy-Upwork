import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import { useToast } from "../context/ToastContext";
import { Alert } from "../components/ui";

export function LoginPage() {
  const { login } = useAuth();
  const { refreshCart } = useCart();
  const { notify } = useToast();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const next = searchParams.get("next") || "/";

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const user = await login(email, password);
      await refreshCart();
      notify(`Welcome back, ${user.full_name}!`, "success");
      navigate(next.startsWith("/") ? next : "/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign in failed.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="container-page flex max-w-md flex-col py-16">
      <div className="card-surface p-8">
        <h1 className="font-display text-2xl font-bold text-stone-900">Sign in</h1>
        <p className="mt-1 text-sm text-stone-500">
          Access your orders, saved addresses, and cart.
        </p>

        {error && (
          <div className="mt-4">
            <Alert variant="error">{error}</Alert>
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label htmlFor="login-email" className="label-text">Email Address</label>
            <input
              id="login-email"
              type="email"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="input-field"
              placeholder="alex.rivera@kestrelgoods.example"
            />
          </div>
          <div>
            <label htmlFor="login-password" className="label-text">Password</label>
            <input
              id="login-password"
              type="password"
              required
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="input-field"
            />
          </div>
          <button type="submit" disabled={submitting} className="btn-primary w-full py-2.5">
            {submitting ? "Signing in..." : "Sign in"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-stone-600">
          New to Kestrel Goods?{" "}
          <Link
            to={`/register${next !== "/" ? `?next=${encodeURIComponent(next)}` : ""}`}
            className="font-semibold text-forest-800 hover:underline"
          >
            Create an account
          </Link>
        </p>

        <div className="mt-6 rounded-xl border border-stone-200 bg-sand-50 p-3.5 text-xs text-stone-600">
          <p className="font-semibold text-stone-800">Local Development Accounts</p>
          <p className="mt-1">Customer: <code>alex.rivera@kestrelgoods.example</code> / <code>CustomerPass123!</code></p>
          <p className="mt-0.5">Admin: <code>admin@kestrelgoods.example</code> / <code>AdminPass123!</code></p>
        </div>
      </div>
    </div>
  );
}
