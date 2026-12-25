import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { ProtectedRoute } from "../components/layout/ProtectedRoute";
import * as AuthModule from "../context/AuthContext";

describe("ProtectedRoute", () => {
  it("redirects unauthenticated visitors to login", () => {
    vi.spyOn(AuthModule, "useAuth").mockReturnValue({
      user: null,
      loading: false,
      isAuthenticated: false,
      isAdmin: false,
      login: vi.fn(),
      register: vi.fn(),
      logout: vi.fn(),
      refreshUser: vi.fn(),
    });

    render(
      <MemoryRouter initialEntries={["/checkout"]}>
        <Routes>
          <Route
            path="/checkout"
            element={
              <ProtectedRoute>
                <div>Secret Checkout</div>
              </ProtectedRoute>
            }
          />
          <Route path="/login" element={<div>Login Screen</div>} />
        </Routes>
      </MemoryRouter>,
    );

    expect(screen.getByText("Login Screen")).toBeInTheDocument();
  });

  it("blocks non-admin users from admin routes", () => {
    vi.spyOn(AuthModule, "useAuth").mockReturnValue({
      user: {
        id: "u-1",
        email: "shopper@kestrelgoods.example",
        full_name: "Shopper",
        role: "customer",
        is_active: true,
        created_at: new Date().toISOString(),
      },
      loading: false,
      isAuthenticated: true,
      isAdmin: false,
      login: vi.fn(),
      register: vi.fn(),
      logout: vi.fn(),
      refreshUser: vi.fn(),
    });

    render(
      <MemoryRouter initialEntries={["/admin"]}>
        <ProtectedRoute requireAdmin>
          <div>Admin Secret</div>
        </ProtectedRoute>
      </MemoryRouter>,
    );

    expect(screen.getByText("Access Denied")).toBeInTheDocument();
  });
});
