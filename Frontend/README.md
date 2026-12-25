# Frontend Guide — Kestrel Goods Storefront & Admin

Built with **React 18**, **TypeScript**, **Vite**, **Tailwind CSS**, and **React Router v6**.

## Features

- **Customer Storefront:** Homepage, searchable/filterable/paginated catalog, product detail with variant switching, slide-over cart drawer + full cart page, guest cart persistence & merge on login, multi-step checkout with saved addresses & simulated gateway options, order confirmation, order history, order timeline, cancellation, and return requests.
- **Admin Console (`/admin`):** Role-protected analytics dashboard, product & variant management, category management, SKU inventory adjustments + movement ledger, order lifecycle transitions with tracking details, coupon management, customer directory, and return request resolution.

## Commands

```bash
npm install
npm run dev       # Dev server on http://localhost:5173 (proxies /api -> :8000)
npm run lint      # TypeScript strict check
npm test          # Vitest + React Testing Library
npm run build     # Production build to dist/
npm run test:e2e  # Playwright E2E suite (requires running backend + frontend)
```

## Environment Variables

- `VITE_API_BASE_URL` (default `/api/v1`)
- `VITE_API_PROXY_TARGET` (default `http://127.0.0.1:8000`)
