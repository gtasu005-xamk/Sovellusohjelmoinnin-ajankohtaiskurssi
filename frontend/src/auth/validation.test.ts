import {describe, expect, test} from "vitest";
import {mapValidationErrors, validateRegister} from "./validation.ts";

describe("validateRegister", () => {
    test("valid form has no errors", () => {
        expect(validateRegister("a@example.com", "Demo1234", "Kayttaja A")).toEqual({});
    });

    test("empty fields give errors", () => {
        const errors = validateRegister("", "", "");
        expect(errors.email).toBe("Sähköposti on pakollinen");
        expect(errors.password).toBe("Salasana on pakollinen");
        expect(errors.display_name).toBe("Nimimerkki on pakollinen");
    });

    test("only spaces counts as empty", () => {
        const errors = validateRegister("   ", "Demo1234", "   ");
        expect(Object.keys(errors).sort()).toEqual(["display_name", "email"]);
    });
});

describe("mapValidationErrors", () => {
    test("maps backend 422 errors to fields", () => {
        const errors = mapValidationErrors([
            {loc: ["body", "password"], msg: "Salasana on liian yleinen"},
            {loc: ["body", "email"], msg: "value is not a valid email address"},
        ]);
        expect(errors).toEqual({
            password: "Salasana on liian yleinen",
            email: "value is not a valid email address",
        });
    });

    test("ignores unknown fields", () => {
        expect(mapValidationErrors([{loc: ["body", "something"], msg: "x"}])).toEqual({});
    });
});
