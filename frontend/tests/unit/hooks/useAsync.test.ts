import { renderHook, waitFor, act } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { useAsync } from "../../../src/hooks/useAsync";

describe("useAsync Hook", () => {
  it("starts in loading state when immediate is true", async () => {
    const asyncFn = () =>
      new Promise((resolve) => setTimeout(() => resolve("success"), 10));
    const { result } = renderHook(() => useAsync(asyncFn, true));

    expect(result.current.loading).toBe(true);
    expect(result.current.data).toBe(null);

    await waitFor(() => expect(result.current.loading).toBe(false));
    expect(result.current.data).toBe("success");
  });

  it("does not start immediately when immediate is false", () => {
    const asyncFn = vi.fn().mockResolvedValue("success");
    const { result } = renderHook(() => useAsync(asyncFn, false));

    expect(result.current.loading).toBe(false);
    expect(asyncFn).not.toHaveBeenCalled();
  });

  it("handles successful execution", async () => {
    const asyncFn = vi.fn().mockResolvedValue("data");
    const { result } = renderHook(() => useAsync(asyncFn, false));

    let response;
    await act(async () => {
      response = await result.current.execute();
    });

    expect(response).toBe("data");
    await waitFor(() => expect(result.current.data).toBe("data"));
    expect(result.current.loading).toBe(false);
  });

  it("handles execution failure", async () => {
    const error = new Error("Failed");
    const asyncFn = vi.fn().mockRejectedValue(error);
    const { result } = renderHook(() => useAsync(asyncFn, false));

    await act(async () => {
      await result.current.execute();
    });

    await waitFor(() => expect(result.current.error).not.toBeNull());
    expect(result.current.error?.message).toBe("Failed");
    expect(result.current.loading).toBe(false);
    expect(result.current.data).toBe(null);
  });
});
