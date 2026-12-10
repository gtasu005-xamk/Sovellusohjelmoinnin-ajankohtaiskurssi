import {describe, expect, test} from "vitest";
import {emptyDraft, toSessionWrite} from "./draft.ts";

describe("toSessionWrite", () => {
    test("trims text and leaves empty fields null", () => {
        const draft = {...emptyDraft(), name: "  Juoksu  ", notes: "   "};
        const body = toSessionWrite(draft);
        expect(body.name).toBe("Juoksu");
        expect(body.notes).toBeNull();
        expect(body.session_at).toBeNull();
        expect(body.intensity).toBeNull();
        expect(body.plan_id).toBeUndefined();
    });

    test("skips measurements without values and converts numbers", () => {
        const draft = {
            ...emptyDraft(),
            name: "Juoksu",
            planId: "3",
            items: [{
                key: 1,
                activityTypeId: 2,
                notes: "",
                measurements: [
                    {unitTypeId: 10, setIndex: null, planned: "5", actual: "4.5"},
                    {unitTypeId: 11, setIndex: null, planned: "", actual: ""},
                ],
            }],
        };
        const body = toSessionWrite(draft);
        expect(body.plan_id).toBe(3);
        expect(body.items[0].measurements).toEqual([
            {unit_type_id: 10, planned_value: 5, actual_value: 4.5, set_index: null},
        ]);
    });
});
