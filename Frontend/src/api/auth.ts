import { apiRequest } from "./client";
import type { Address, AuthResponse, User } from "../types";

export const authApi = {
  register(payload: { email: string; full_name: string; password: string; phone?: string }) {
    return apiRequest<AuthResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  login(payload: { email: string; password: string }) {
    return apiRequest<AuthResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  logout(refreshToken: string | null) {
    return apiRequest<{ message: string }>("/auth/logout", {
      method: "POST",
      body: JSON.stringify({ refresh_token: refreshToken }),
      skipAuthRefresh: true,
    });
  },
  me() {
    return apiRequest<User>("/auth/me");
  },
  updateProfile(payload: { full_name: string; phone?: string | null }) {
    return apiRequest<User>("/users/me", {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },
  changePassword(payload: { current_password: string; new_password: string }) {
    return apiRequest<{ message: string }>("/users/me/password", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  listAddresses() {
    return apiRequest<Address[]>("/users/me/addresses");
  },
  createAddress(payload: Omit<Address, "id" | "user_id" | "created_at" | "updated_at">) {
    return apiRequest<Address>("/users/me/addresses", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  updateAddress(id: string, payload: Partial<Address>) {
    return apiRequest<Address>(`/users/me/addresses/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },
  deleteAddress(id: string) {
    return apiRequest<{ message: string }>(`/users/me/addresses/${id}`, {
      method: "DELETE",
    });
  },
};
