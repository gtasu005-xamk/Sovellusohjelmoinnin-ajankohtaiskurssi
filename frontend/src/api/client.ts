import {clearToken, getToken} from "../auth/token.ts";
import type {ProgressFilters, SessionFilters} from "./queryKeys.ts";


const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export class ApiError extends Error {
    status: number;

    constructor(status: number, message: string) {
        super(message);
        this.status = status;
    }
}

export function failureMessage(error: Error): string {
    if (error instanceof ApiError) {
        return error.message;
    }
    if (error instanceof TypeError) {
        return "Palvelimeen ei saatu yhteyttä.";
    }
    return error.message;
}

function buildHeaders(): HeadersInit {
    const headers: Record<string, string> = {"Content-Type": "application/json"};
    const token = getToken();
    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }
    return headers;
}

async function request(method: string, path: string, body?: unknown): Promise<Response> {
    const response = await fetch(`${API_BASE_URL}${path}`, {
        method,
        headers: buildHeaders(),
        body: body === undefined ? undefined : JSON.stringify(body),
    });
    if (response.status === 401 && path !== "/auth/login") {
        clearToken();
    }
    return response;
}

export function apiGet(path: string): Promise<Response> {
    return request("GET", path);
}

export function apiPost(path: string, body: unknown): Promise<Response> {
    return request("POST", path, body);
}

async function errorFromResponse(response: Response): Promise<ApiError> {
    const data = await response.json().catch(() => null);
    let detail = response.statusText;
    if (typeof data?.detail === "string") {
        detail = data.detail;
    } else if (Array.isArray(data?.detail) && data.detail.length > 0) {
        detail = data.detail[0].msg;
    }
    return new ApiError(response.status, `${response.status}: ${detail}`);
}

export async function apiFetch<T>(path: string, method = "GET", body?: unknown): Promise<T> {
    const response = await request(method, path, body);
    if (!response.ok) {
        throw await errorFromResponse(response);
    }
    if (response.status === 204) {
        return undefined as T;
    }
    return response.json();
}



export type Measurement = {
    id: number;
    unit_type_id: number;
    planned_value: number | null;
    actual_value: number | null;
    set_index: number | null;
}

export type SessionItem = {
    id: number;
    activity_type_id: number;
    sort_order: number;
    notes: string | null;
    measurements: Measurement[];
}

export type Session = {
    id: number;
    user_id: number;
    name: string;
    session_at: string | null;
    status: string;
    notes: string | null;
    intensity: number | null;
    plan_id: number | null;
    source_session_id: number | null;
    items: SessionItem[];
}

export type Plan = {
    id: number;
    name: string;
    notes: string | null;
    start_date: string | null;
    length_weeks: number | null;
}

export type PlanDetail = Plan & {
    sessions: Session[];
}

export type PlanWrite = {
    name: string;
    notes: string | null;
    start_date: string | null;
    length_weeks: number | null;
}

export type UnitLink = {
    unit_type_id: number;
    sort_order: number;
    is_required: boolean;
    per_set: boolean;
    unit_type: {
        id: number;
        name: string;
        slug: string;
    };
}

export type ActivityType = {
    id: number;
    name: string;
    slug: string;
    unit_links: UnitLink[];
    is_system: boolean;
}

export type SessionWrite = {
    name: string;
    session_at: string | null;
    status: string;
    notes: string | null;
    intensity: number | null;
    plan_id?: number;
    items: {
        activity_type_id: number;
        sort_order: number;
        notes: string | null;
        measurements: {
            unit_type_id: number;
            planned_value: number | null;
            actual_value: number | null;
            set_index: number | null;
        }[];
    }[];
}


export type SessionPage = {
    items: Session[];
    total: number;
    page: number;
    limit: number | null;
}

export function listSessions(filters: SessionFilters): Promise<SessionPage> {
    const params = new URLSearchParams();
    if (filters.from) {
        params.set("from", new Date(`${filters.from}T00:00:00`).toISOString());
    }
    if (filters.to) {
        params.set("to", new Date(`${filters.to}T23:59:59.999`).toISOString());
    }
    if (filters.status) {
        params.set("status", filters.status);
    }
    if (filters.activityTypeId !== undefined) {
        params.set("activity_type_id", String(filters.activityTypeId));
    }
    if (filters.unscheduled !== undefined) {
        params.set("unscheduled", String(filters.unscheduled));
    }
    if (filters.planId !== undefined) {
        params.set("plan_id", String(filters.planId));
    }
    if (filters.page !== undefined) {
        params.set("page", String(filters.page));
    }
    if (filters.limit !== undefined) {
        params.set("limit", String(filters.limit));
    }
    const query = params.toString();
    return apiFetch<SessionPage>(query ? `/sessions?${query}` : "/sessions");
}

export function listPlans(): Promise<Plan[]> {
    return apiFetch<Plan[]>("/plans");
}

export function listActivityTypes(): Promise<ActivityType[]> {
    return apiFetch<ActivityType[]>("/activity-types");
}

export function getSession(id: number): Promise<Session> {
    return apiFetch<Session>(`/sessions/${id}`);
}

export function createSession(body: SessionWrite): Promise<Session> {
    return apiFetch<Session>("/sessions", "POST", body);
}

export function updateSession(id: number, body: SessionWrite): Promise<Session> {
    return apiFetch<Session>(`/sessions/${id}`, "PATCH", body);
}

export function cloneSession(id: number, body: {name: string; session_at: string | null}): Promise<Session> {
    return apiFetch<Session>(`/sessions/${id}/clone`, "POST", body);
}

export function deleteSession(id: number): Promise<void> {
    return apiFetch<void>(`/sessions/${id}`, "DELETE");
}

export type CalendarEntry = {
    id: number;
    name: string;
    session_at: string;
    status: string;
    plan_id: number | null;
    source_session_id: number | null;
}

export function getCalendar(from: string, to: string, planId?: number): Promise<CalendarEntry[]> {
    const params = new URLSearchParams();
    params.set("from", from);
    params.set("to", to);
    if (planId !== undefined) {
        params.set("plan_id", String(planId));
    }
    return apiFetch<CalendarEntry[]>(`/calendar?${params.toString()}`);
}

export function getPlan(id: number): Promise<PlanDetail> {
    return apiFetch<PlanDetail>(`/plans/${id}`);
}

export function createPlan(body: PlanWrite): Promise<Plan> {
    return apiFetch<Plan>("/plans", "POST", body);
}

export function updatePlan(id: number, body: PlanWrite): Promise<Plan> {
    return apiFetch<Plan>(`/plans/${id}`, "PATCH", body);
}

export function deletePlan(id: number): Promise<void> {
    return apiFetch<void>(`/plans/${id}`, "DELETE");
}

export function attachSession(planId: number, sessionId: number): Promise<PlanDetail> {
    return apiFetch<PlanDetail>(`/plans/${planId}/sessions/${sessionId}`, "POST");
}

export function detachSession(planId: number, sessionId: number): Promise<PlanDetail> {
    return apiFetch<PlanDetail>(`/plans/${planId}/sessions/${sessionId}`, "DELETE");
}


export type Goal = {
    id: number;
    unit_type_id: number;
    activity_type_id: number | null;
    target_value: number;
    period: string;
    active: boolean;
}

export type GoalWrite = {
    unit_type_id: number;
    activity_type_id: number | null;
    target_value: number;
    period: string;
}

export function listGoals(active?: boolean): Promise<Goal[]> {
    if (active === undefined) {
        return apiFetch<Goal[]>("/goals");
    }
    return apiFetch<Goal[]>(`/goals?active=${active}`);
}

export function createGoal(body: GoalWrite): Promise<Goal> {
    return apiFetch<Goal>("/goals", "POST", body);
}

export function setGoalActive(id: number, active: boolean): Promise<Goal> {
    return apiFetch<Goal>(`/goals/${id}`, "PATCH", {active: active});
}


export type ProgressPoint = {
    period_label: string;
    period_start: string;
    value: number;
}

export type ActivitySummary = {
    activity_slug: string;
    session_count: number;
    duration_min: number;
    distance_km: number;
}

export type StatsSummary = {
    session_count: number;
    total_duration_min: number;
    total_distance_km: number;
    avg_intensity: number | null;
    by_activity: ActivitySummary[];
}

export function getProgress(filters: ProgressFilters): Promise<ProgressPoint[]> {
    const params = new URLSearchParams();
    params.set("from", filters.from);
    params.set("to", filters.to);
    params.set("metric", filters.metric);
    params.set("granularity", filters.granularity);
    return apiFetch<ProgressPoint[]>(`/stats/progress?${params.toString()}`);
}

export type GoalProgress = {
    goal_id: number;
    unit_type_id: number;
    unit_name: string;
    activity_type_id: number | null;
    activity_name: string | null;
    period: string;
    period_start: string;
    period_end: string;
    target_value: number;
    total: number;
    percent: number;
}

export async function downloadStatsCsv(from: string, to: string, filename: string): Promise<void> {
    const params = new URLSearchParams();
    params.set("from", from);
    params.set("to", to);
    const response = await apiGet(`/stats/export?${params.toString()}`);
    if (!response.ok) {
        throw new ApiError(response.status, `${response.status}: ${response.statusText}`);
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);
}

export type StatsCompare = {
    previous_from: string;
    previous_to: string;
    current: StatsSummary;
    previous: StatsSummary;
    delta: {
        session_count: number;
        total_duration_min: number;
        total_distance_km: number;
    };
}

export function getCompare(from: string, to: string): Promise<StatsCompare> {
    const params = new URLSearchParams();
    params.set("from", from);
    params.set("to", to);
    return apiFetch<StatsCompare>(`/stats/compare?${params.toString()}`);
}

export function getGoalProgress(): Promise<GoalProgress[]> {
    return apiFetch<GoalProgress[]>("/stats/goals");
}

export function getStatsSummary(from: string, to: string): Promise<StatsSummary> {
    const params = new URLSearchParams();
    params.set("from", from);
    params.set("to", to);
    return apiFetch<StatsSummary>(`/stats/summary?${params.toString()}`);
}


export type InsightRequest = {
    period: string;
    focus?: string;
    refresh: boolean;
    model?: string;
}

export type ModelList = {
    provider: string;
    default_model: string | null;
    models: string[];
}

export function listAiModels(): Promise<ModelList> {
    return apiFetch<ModelList>("/ai/models");
}

export type Insight = {
    period: string;
    summary: string;
    strengths: string[];
    recommendations: string[];
    caveats: string[];
    cached: boolean;
    generated_at: string | null;
}

export function createInsight(body: InsightRequest): Promise<Insight> {
    return apiFetch<Insight>("/ai/insights", "POST", body);
}

export async function streamInsight(body: InsightRequest, onToken: (text: string) => void): Promise<Insight> {
    const response = await request("POST", "/ai/insights/stream", body);
    if (!response.ok || !response.body) {
        throw await errorFromResponse(response);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let result: Insight | null = null;

    while (true) {
        const {done, value} = await reader.read();
        if (done) {
            break;
        }
        buffer += decoder.decode(value, {stream: true});
        const blocks = buffer.split("\n\n");
        buffer = blocks.pop() ?? "";

        for (const block of blocks) {
            let event = "";
            let data = "";
            for (const line of block.split("\n")) {
                if (line.startsWith("event: ")) {
                    event = line.slice(7);
                } else if (line.startsWith("data: ")) {
                    data += line.slice(6);
                }
            }
            if (data === "") {
                continue;
            }
            const payload = JSON.parse(data);
            if (event === "token") {
                onToken(payload.text);
            } else if (event === "error") {
                throw new ApiError(payload.status, `${payload.status}: ${payload.detail}`);
            } else if (event === "done") {
                result = payload;
            }
        }
    }

    if (result === null) {
        throw new ApiError(502, "502: Stream ended without a result");
    }
    return result;
}
