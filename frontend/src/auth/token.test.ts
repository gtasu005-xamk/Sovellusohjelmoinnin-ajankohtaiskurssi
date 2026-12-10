import {beforeEach, describe, expect, test, vi} from "vitest";
import {clearToken, getToken, setToken} from "./token.ts";

function fakeStorage() {
    const values = new Map<string, string>();
    return {
        getItem: (key: string) => values.get(key) ?? null,
        setItem: (key: string, value: string) => values.set(key, value),
        removeItem: (key: string) => values.delete(key),
    };
}

describe("token storage", () => {
    beforeEach(() => {
        vi.stubGlobal("localStorage", fakeStorage());
    });

    test("no token at start", () => {
        expect(getToken()).toBeNull();
    });

    test("setToken saves and getToken reads it", () => {
        setToken("abc123");
        expect(getToken()).toBe("abc123");
    });

    test("setToken replaces old token", () => {
        setToken("old");
        setToken("new");
        expect(getToken()).toBe("new");
    });

    test("clearToken removes token", () => {
        setToken("abc123");
        clearToken();
        expect(getToken()).toBeNull();
    });
});
