import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { cartApi } from "../api/cart";
import { setGuestCartToken } from "../api/client";
import type { Cart } from "../types";
import { useAuth } from "./AuthContext";

interface CartContextValue {
  cart: Cart | null;
  loading: boolean;
  drawerOpen: boolean;
  setDrawerOpen: (open: boolean) => void;
  refreshCart: (shippingMethod?: "standard" | "express") => Promise<Cart | null>;
  addItem: (variantId: string, quantity?: number) => Promise<Cart>;
  updateItem: (itemId: string, quantity: number) => Promise<Cart>;
  removeItem: (itemId: string) => Promise<Cart>;
  clearCart: () => Promise<Cart>;
  applyCoupon: (code: string) => Promise<Cart>;
  removeCoupon: () => Promise<Cart>;
  setCartDirect: (cart: Cart | null) => void;
}

const CartContext = createContext<CartContextValue | undefined>(undefined);

export function CartProvider({ children }: { children: React.ReactNode }) {
  const { user, loading: authLoading } = useAuth();
  const [cart, setCart] = useState<Cart | null>(null);
  const [loading, setLoading] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);

  const syncToken = useCallback((nextCart: Cart) => {
    if (nextCart.guest_token) {
      setGuestCartToken(nextCart.guest_token);
    }
    setCart(nextCart);
    return nextCart;
  }, []);

  const refreshCart = useCallback(
    async (shippingMethod: "standard" | "express" = "standard") => {
      setLoading(true);
      try {
        const data = await cartApi.getCart(shippingMethod);
        return syncToken(data);
      } catch {
        return null;
      } finally {
        setLoading(false);
      }
    },
    [syncToken],
  );

  useEffect(() => {
    if (!authLoading) {
      refreshCart();
    }
  }, [authLoading, user?.id, refreshCart]);

  const addItem = useCallback(
    async (variantId: string, quantity = 1) => {
      const data = await cartApi.addItem(variantId, quantity);
      return syncToken(data);
    },
    [syncToken],
  );

  const updateItem = useCallback(
    async (itemId: string, quantity: number) => {
      const data = await cartApi.updateItem(itemId, quantity);
      return syncToken(data);
    },
    [syncToken],
  );

  const removeItem = useCallback(
    async (itemId: string) => {
      const data = await cartApi.removeItem(itemId);
      return syncToken(data);
    },
    [syncToken],
  );

  const clearCart = useCallback(async () => {
    const data = await cartApi.clearCart();
    return syncToken(data);
  }, [syncToken]);

  const applyCoupon = useCallback(
    async (code: string) => {
      const data = await cartApi.applyCoupon(code);
      return syncToken(data);
    },
    [syncToken],
  );

  const removeCoupon = useCallback(async () => {
    const data = await cartApi.removeCoupon();
    return syncToken(data);
  }, [syncToken]);

  return (
    <CartContext.Provider
      value={{
        cart,
        loading,
        drawerOpen,
        setDrawerOpen,
        refreshCart,
        addItem,
        updateItem,
        removeItem,
        clearCart,
        applyCoupon,
        removeCoupon,
        setCartDirect: setCart,
      }}
    >
      {children}
    </CartContext.Provider>
  );
}

export function useCart() {
  const ctx = useContext(CartContext);
  if (!ctx) throw new Error("useCart must be used within CartProvider");
  return ctx;
}
