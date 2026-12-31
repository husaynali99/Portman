import { describe, expect, it } from "vitest";
import { INITIAL_SIM_STATE, runSimulatedCommand } from "../../lib/terminal-sim";

describe("runSimulatedCommand", () => {
  it("lists simulated ports and frees port 5000 on kill", () => {
    const lsBefore = runSimulatedCommand("portman ls", INITIAL_SIM_STATE);
    expect(lsBefore.lines.join("\n")).toContain("5000");

    const killRes = runSimulatedCommand("portman kill 5000", INITIAL_SIM_STATE);
    expect(killRes.nextState.port5000Occupied).toBe(false);
    expect(killRes.lines.join("\n")).toContain("now free");

    const freeAfter = runSimulatedCommand("portman free 5000", killRes.nextState);
    expect(freeAfter.lines.join("\n")).toContain("exit code = 0");
  });

  it("handles unknown commands safely", () => {
    const res = runSimulatedCommand("rm -rf /", INITIAL_SIM_STATE);
    expect(res.lines[0]).toContain("Unknown simulated command");
  });
});
