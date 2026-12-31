import { describe, expect, it } from "vitest";
import { DOC_SECTIONS } from "../../lib/docs-data";

describe("DOC_SECTIONS", () => {
  it("contains unique section IDs and required topics", () => {
    const ids = DOC_SECTIONS.map((s) => s.id);
    expect(new Set(ids).size).toBe(ids.length);
    expect(ids).toContain("getting-started");
    expect(ids).toContain("command-reference");
    expect(ids).toContain("exit-codes");
    expect(ids).toContain("python-api");
    expect(ids).toContain("security-model");
  });
});
