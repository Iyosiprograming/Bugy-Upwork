import { describe, expect, it } from "vitest";
import { formatMoney, orderStatusStyle, slugify } from "../lib/format";

describe("format utilities", () => {
  it("formats integer cents into USD currency strings", () => {
    expect(formatMoney(0)).toBe("$0.00");
    expect(formatMoney(895)).toBe("$8.95");
    expect(formatMoney(18900)).toBe("$189.00");
    expect(formatMoney(125050)).toBe("$1,250.50");
  });

  it("slugifies names cleanly", () => {
    expect(slugify("Summit 28L Daypack!")).toBe("summit-28l-daypack");
    expect(slugify("  Workspace & Tech  ")).toBe("workspace-tech");
  });

  it("maps order statuses to badge styles", () => {
    expect(orderStatusStyle("paid")).toContain("emerald");
    expect(orderStatusStyle("refunded")).toContain("rose");
  });
});
