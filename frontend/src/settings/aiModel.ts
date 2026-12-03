const MODEL_KEY = "ai_model";

export function getAiModel(): string | null {
    return localStorage.getItem(MODEL_KEY);
}

export function setAiModel(model: string): void {
    localStorage.setItem(MODEL_KEY, model);
}

export function clearAiModel(): void {
    localStorage.removeItem(MODEL_KEY);
}
